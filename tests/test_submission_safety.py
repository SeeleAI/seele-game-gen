"""Exercise the CLI at the HTTP boundary without sending paid requests."""

import io
import json
from http.client import IncompleteRead
from pathlib import Path
from unittest import TestCase
from urllib.error import HTTPError

from test_koin_guidance import JOB, OPERATION, PROMPT, CliTestCase, accepted, rejected

ARGS = ("--prompt", PROMPT, "--operation-id", OPERATION)


def response(body):
    result = accepted()
    result.__enter__.return_value.read.side_effect = [body]
    return result


class SubmissionTests(CliTestCase):
    def test_uncertain_submissions_stop_after_one_request(self):
        for command in [("create",), ("continue", JOB)]:
            for body in [TimeoutError(), IncompleteRead(b"x"), ConnectionResetError(),
                         b"{", b"\xff", b"", b"[]", b'{"data":{}}', b'{"job_id":123}',
                         b'{"ok":false,"data":{"job_id":"ignored"}}',
                         b'{"job_id":"x","artifacts":[false]}',
                         b'{"job_id":"x","error":{"code":"BAD"}}']:
                with self.subTest(command=command, body=body):
                    self.http.reset_mock()
                    self.http.return_value = response(body)
                    error = self.invoke(*command, *ARGS, "--wait", exit_code=2)["error"]
                    self.assertEqual(error["code"], "SUBMISSION_STATUS_UNKNOWN")
                    self.assertEqual(error["operation_id"], OPERATION)
                    self.assertFalse(error["retryable"])
                    if command[0] == "continue":
                        self.assertEqual(error["project_id"], JOB)
                    self.http.assert_called_once()
                    self.assertFalse(self.history.exists())

    def test_empty_explicit_operation_id_cannot_fall_back_to_legacy(self):
        result = self.invoke("create", "--prompt", PROMPT, "--operation-id", "", exit_code=2)
        self.assertEqual(result["error"]["code"], "INVALID_OPERATION_ID")
        self.http.assert_not_called()

    def test_empty_project_never_turns_into_create(self):
        result = self.invoke("continue", "", *ARGS, exit_code=2)
        self.assertEqual(result["error"]["code"], "INVALID_JOB_ID")
        self.http.assert_not_called()

    def test_empty_poll_response_cannot_confirm_progress(self):
        self.http.side_effect = [accepted(), response(b"")]
        result = self.invoke("create", *ARGS, "--wait", "--timeout", "0", exit_code=2)
        self.assertEqual(result["job_id"], JOB)
        self.assertEqual(result["error"]["code"], "INVALID_RESPONSE")

    def test_wrong_job_cannot_confirm_a_step(self):
        self.http.return_value = accepted(job_id="other")
        error = self.invoke("continue", JOB, *ARGS, exit_code=2)["error"]
        self.assertEqual(error["code"], "SUBMISSION_STATUS_UNKNOWN")
        self.assertEqual(error["project_id"], JOB)
        self.assertFalse(self.history.exists())

    def test_timeout_during_resume_keeps_original_operation(self):
        self.http.side_effect = TimeoutError()
        error = self.invoke("continue", JOB, *ARGS, "--resume", exit_code=2)["error"]
        self.assertEqual(error["operation_id"], OPERATION)
        self.assertEqual(error["project_id"], JOB)
        self.assertFalse(error["retryable"])
        self.http.assert_called_once()

    def test_gateway_errors_do_not_encourage_resubmission(self):
        for failure in [
            rejected(502, code="UPSTREAM_INVALID_RESPONSE", message="Invalid response"),
            HTTPError("https://api.example", 503, "Unavailable", {}, io.BytesIO(b"[]")),
            HTTPError("https://api.example", 504, "Timeout", {}, io.BytesIO(b"<html>")),
        ]:
            with self.subTest(status=failure.code):
                self.http.reset_mock()
                self.http.side_effect = failure
                error = self.invoke("continue", JOB, *ARGS, exit_code=2)["error"]
                self.assertEqual(error["project_id"], JOB)
                self.assertEqual(error["operation_id"], OPERATION)
                self.assertFalse(error["retryable"])
                self.assertNotIn("retry later", error["guidance"].lower())
                self.http.assert_called_once()

    def test_poll_read_failure_preserves_accepted_job(self):
        self.http.side_effect = [accepted(), response(TimeoutError())]
        result = self.invoke("create", *ARGS, "--wait", exit_code=2)
        self.assertEqual(result["job_id"], JOB)
        self.assertNotEqual(result["error"]["code"], "SUBMISSION_STATUS_UNKNOWN")
        self.assertEqual([call.args[0].method for call in self.http.call_args_list], ["POST", "GET"])

    def test_bad_poll_data_does_not_lose_job_context(self):
        for fields in ({"status": []}, {"status": "finished", "meta": 1}, {"status": {"x": 1}}):
            with self.subTest(fields=fields):
                self.http.return_value = accepted(**fields)
                result = self.invoke("wait", JOB, "--timeout", "0", exit_code=2)
                self.assertEqual(result["error"]["code"], "INVALID_RESPONSE")
                self.assertEqual(result["job_id"], JOB)

    def test_wait_deadline_allows_read_only_polling(self):
        self.http.side_effect = [accepted(), accepted()]
        result = self.invoke("create", *ARGS, "--wait", "--timeout", "0")
        self.assertEqual((result["job_id"], result["status"]), (JOB, "timeout"))
        poll = self.http.call_args.args[0]
        self.assertEqual(poll.method, "GET")
        self.assertIsNone(poll.get_header("Idempotency-key"))
        self.assertIsNone(poll.get_header("X-seele-client"))

    def test_upload_does_not_carry_job_headers(self):
        path = self.history.with_name("image.png")
        path.write_bytes(b"test")
        self.http.side_effect = [accepted(file_id="f", upload_url="https://files.example/f"),
                                 response(b"")]
        self.invoke("upload", str(path))
        for call in self.http.call_args_list:
            request = call.args[0]
            self.assertIsNone(request.get_header("Idempotency-key"))
            self.assertIsNone(request.get_header("X-seele-client"))
        self.assertIsNone(request.get_header("Authorization"))


class HistoryTests(CliTestCase):
    def test_create_replay_preserves_completed_job_and_steps(self):
        original = [{"job_id": JOB, "last_status": "finished", "summary": "done",
                     "iterations": [{"step_id": "one"}]}]
        self.history.write_text(json.dumps(original))
        self.http.return_value = accepted(already_started=True)
        result = self.invoke("create", *ARGS)
        self.assertTrue(result["data"]["already_started"])
        self.assertEqual(json.loads(self.history.read_text()), original)

    def test_duplicate_step_receipts_do_not_reopen_completed_project(self):
        self.history.write_text(json.dumps([{"job_id": JOB}]))
        self.http.side_effect = [accepted(step_id="one"), accepted(status="finished"),
                                 accepted(step_id="one", already_started=True),
                                 accepted(step_id="one")]
        self.invoke("continue", JOB, *ARGS)
        self.invoke("status", JOB)
        self.invoke("continue", JOB, *ARGS)
        self.invoke("continue", JOB, "--prompt", PROMPT)
        entry = json.loads(self.history.read_text())[0]
        self.assertEqual(entry["last_status"], "finished")
        self.assertEqual(len(entry["iterations"]), 1)

    def test_distinct_operations_can_use_the_same_prompt(self):
        self.history.write_text(json.dumps([{"game_id": JOB}]))
        self.http.return_value = accepted()
        self.invoke("continue", JOB, *ARGS)
        self.invoke("continue", JOB, *ARGS)
        self.invoke("continue", JOB, "--prompt", PROMPT, "--operation-id", "another")
        entry = self.invoke("recent")["data"]["jobs"][0]
        self.assertEqual(entry["job_id"], JOB)
        self.assertEqual(len(entry["iterations"]), 2)

    def test_replay_without_history_records_only_known_job(self):
        self.http.return_value = accepted(already_started=True)
        self.invoke("continue", JOB, *ARGS)
        entry = self.invoke("recent")["data"]["jobs"][0]
        self.assertEqual(entry["job_id"], JOB)
        self.assertFalse(entry.get("iterations"))
        self.assertNotEqual(entry.get("last_status"), "processing")


class PackagingTests(TestCase):
    def test_plugin_versions_and_existing_connections(self):
        root = Path(__file__).resolve().parents[1]
        claude = json.loads((root / ".claude-plugin/plugin.json").read_text())
        codex = json.loads((root / ".codex-plugin/plugin.json").read_text())
        for plugin in (claude, codex):
            self.assertEqual(plugin["name"], "seele")
            self.assertEqual(plugin["version"], "1.0.1")
        remote = json.loads((root / codex["mcpServers"]).read_text())["mcpServers"]["seele"]
        self.assertEqual(remote["url"], "https://openapi.seeles.ai/mcp")
        self.assertEqual(remote["bearer_token_env_var"], "SEELE_API_KEY")
        self.assertEqual(claude["mcpServers"]["seele"]["url"], remote["url"])
        self.assertTrue(claude["userConfig"]["api_key"]["sensitive"])
