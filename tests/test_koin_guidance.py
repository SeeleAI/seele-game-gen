"""CLI contracts for the Skill's HTTP fallback, without network or real job history."""

import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from scripts import seele_client as client

JOB = "0f8fad5b-d9cb-469f-a165-70867728950e"
OPERATION = "fc7209f0-65fa-4078-ad2b-32d2b8ea9dc1"
PROMPT = "A fox running"
TOP_UP = "https://www.seeles.ai/koin"


def rejected(status, **error):
    body = io.BytesIO(json.dumps({"ok": False, "error": error}).encode())
    return HTTPError("https://api.example/jobs", status, "Rejected", {}, body)


def accepted(**fields):
    response = MagicMock()
    response.__enter__.return_value.read.return_value = json.dumps(
        {"ok": True, "data": {"job_id": JOB, "status": "processing", **fields}}
    ).encode()
    return response


class CliTestCase(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.history = Path(directory.name) / "jobs.json"
        self.start(patch.object(client, "HISTORY_FILE", self.history))
        self.start(patch.object(client, "LEGACY_HISTORY_FILE", Path(directory.name) / "old.json"))
        self.start(patch.dict(os.environ, {
            "SEELE_API_KEY": "test-only",
            "SEELE_BASE_URL": "https://api.example/v2/api",
        }))
        self.http = self.start(patch("urllib.request.urlopen"))

    def start(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def invoke(self, *args, exit_code=0):
        output, errors = io.StringIO(), io.StringIO()
        code = 0
        with redirect_stdout(output), redirect_stderr(errors):
            try:
                client.main(list(args))
            except SystemExit as exc:
                code = exc.code
        self.assertEqual(code, exit_code, errors.getvalue())
        self.assertTrue(output.getvalue(), errors.getvalue())
        return json.loads(output.getvalue())



class KoinGuidanceTests(CliTestCase):
    def test_legacy_create_syntax_and_history(self):
        self.http.return_value = accepted()
        result = self.invoke("create", "--prompt", PROMPT)
        self.assertEqual(result["data"]["job_id"], JOB)
        self.assertEqual(json.loads(self.history.read_text())[0]["job_id"], JOB)
        self.http.assert_called_once()
        request = self.http.call_args.args[0]
        self.assertIsNone(request.get_header("Idempotency-key"))
        self.assertEqual(json.loads(request.data)["model"], "Seele03-flash")

    def test_legacy_invocation_also_requests_mcp_guidance(self):
        self.http.return_value = accepted()
        self.invoke("create", "--prompt", PROMPT)
        request = self.http.call_args.args[0]
        self.assertEqual(request.get_header("X-seele-client"), "seele-mcp")

    def assert_operation(self, args, path):
        self.http.return_value = accepted()
        self.invoke(*args, "--prompt", PROMPT, "--operation-id", OPERATION)
        self.http.assert_called_once()
        request = self.http.call_args.args[0]
        self.assertTrue(request.full_url.endswith(path))
        self.assertEqual(request.get_header("Idempotency-key"), OPERATION)
        self.assertEqual(request.get_header("X-seele-client"), "seele-mcp")

    def test_stable_operation_id_for_create(self):
        self.assert_operation(["create"], "/jobs")

    def test_stable_operation_id_for_continue(self):
        self.assert_operation(["continue", JOB], f"/jobs/{JOB}/steps")

    def test_low_balance_preserves_manual_payment_and_resume_fields(self):
        error = dict(
            code="INSUFFICIENT_KOIN", message="Low balance", balance=35, required_koin=80,
            shortfall_koin=45, action="TOP_UP", action_url=TOP_UP, retryable=False,
            project_id=JOB, operation_id=OPERATION,
        )
        self.http.side_effect = rejected(402, **error)
        result = self.invoke("continue", JOB, "--prompt", PROMPT, "--wait", exit_code=2)
        self.http.assert_called_once()
        self.assertFalse(result["ok"])
        self.assertFalse(self.history.exists())
        for field, value in error.items():
            self.assertIn(field, result["error"])
            self.assertEqual(result["error"][field], value)

    def test_no_quote_no_invented_price(self):
        self.http.side_effect = rejected(
            402, code="INSUFFICIENT_KOIN", message="Low balance", balance=0,
            action_url=TOP_UP, retryable=False, project_id=JOB, operation_id=OPERATION,
        )
        error = self.invoke("create", "--prompt", PROMPT, exit_code=2)["error"]
        self.http.assert_called_once()
        self.assertEqual(error.get("balance"), 0)
        self.assertEqual(error.get("project_id"), JOB)
        self.assertEqual(error.get("action_url"), TOP_UP)
        self.assertNotIn("required_koin", error)
        self.assertNotIn("shortfall_koin", error)

    def test_resume_only_targets_the_original_job_with_same_operation(self):
        self.http.return_value = accepted()
        self.invoke("continue", JOB, "--prompt", PROMPT, "--operation-id", OPERATION, "--resume")
        self.http.assert_called_once()
        request = self.http.call_args.args[0]
        self.assertTrue(request.full_url.endswith(f"/jobs/{JOB}/steps"))
        self.assertEqual(request.get_header("Idempotency-key"), OPERATION)
        self.assertIs(json.loads(request.data).get("resume"), True)

    def test_network_and_plan_failures_do_not_prompt_payment_or_retry(self):
        for failure, code in [
            (URLError("timeout"), "NETWORK_ERROR"),
            (rejected(403, code="SUBSCRIPTION_REQUIRED", message="Plan"), "SUBSCRIPTION_REQUIRED"),
        ]:
            with self.subTest(code=code):
                self.http.reset_mock()
                self.http.side_effect = failure
                result = self.invoke("create", "--prompt", PROMPT, "--wait", exit_code=2)
                self.http.assert_called_once()
                self.assertEqual(result["error"]["code"], code)
                self.assertNotIn(TOP_UP, json.dumps(result))
                self.assertNotIn("test-only", json.dumps(result))

    def test_resume_requires_id_before_sending(self):
        result = self.invoke("create", "--prompt", PROMPT, "--resume", exit_code=2)
        self.assertEqual(result["error"]["code"], "INVALID_OPERATION_ID")
        self.http.assert_not_called()

    def test_confirmation_preserves_quote_without_payment_link(self):
        self.http.side_effect = rejected(
            402, code="CONFIRM_RESUME", message="Ready", action="CONFIRM_RESUME",
            balance=120, required_koin=80, shortfall_koin=0, action_url=TOP_UP,
            project_id=JOB, operation_id=OPERATION,
        )
        error = self.invoke("create", "--prompt", PROMPT, exit_code=2)["error"]
        self.assertEqual(error["action"], "CONFIRM_RESUME")
        self.assertEqual((error["balance"], error["required_koin"], error["shortfall_koin"]),
                         (120, 80, 0))
        self.assertFalse(error["retryable"])
        self.assertNotIn("action_url", error)
        self.http.assert_called_once()

    def test_pending_is_neither_a_retry_nor_a_payment_request(self):
        self.http.side_effect = rejected(
            409, code="OPERATION_PENDING", message="Pending", operation_id=OPERATION,
            action_url=TOP_UP, project_id=JOB, retryable=False,
        )
        error = self.invoke("create", "--prompt", PROMPT, exit_code=2)["error"]
        self.assertFalse(error["retryable"])
        self.assertEqual(error["operation_id"], OPERATION)
        self.assertNotIn(TOP_UP, json.dumps(error))
        self.http.assert_called_once()
