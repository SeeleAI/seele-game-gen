#!/usr/bin/env python3
"""
Seele Game Generation API client.

A thin, structured wrapper around the Seele OpenAPI v2 jobs endpoints that
handles HTTP, polling, error mapping, and local job-history persistence so that
LLM agents can drive game generation reliably across turns.

Results and API errors are single JSON objects on stdout.
Progress goes to stderr.

Commands:
    create   Create a new game-generation job.
    status   Query a job's current generation status (one-shot).
    wait     Poll a job until it finishes, errors, or times out.
    continue Continue/modify an existing job by adding a new step.
    upload   Upload a local file and return its file_id.
    recent   List recently created jobs from local history.
"""

from __future__ import annotations

import argparse
import http.client
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, NoReturn

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_BASE_URL = "https://openapi.seeles.ai/v2/api"
ENV_BASE_URL = "SEELE_BASE_URL"
ENV_API_KEY_PRIMARY = "SEELE_API_KEY"
ENV_API_KEY_FALLBACK = "CODE4AGENT_API_KEY"

DEFAULT_POLL_INTERVAL_SECONDS = 15
DEFAULT_POLL_TIMEOUT_SECONDS = 30 * 60  # 30 minutes

HISTORY_FILE = Path.cwd() / ".seele_jobs.json"
LEGACY_HISTORY_FILE = Path.cwd() / ".seele_games.json"
HISTORY_MAX_ENTRIES = 20

MAX_UPLOAD_SIZE_BYTES = 25 * 1024 * 1024  # 25 MiB, per API schema
MODEL_CHOICES = ["Seele03-flash", "Seele03-pro", "Seele02-flash", "Seele02-pro", "Seele01-flash", "Seele01-pro"]
DEFAULT_MODEL = "Seele03-flash"
ENGINE_CHOICES = ["threejs", "unity", "unreal"]

# Map of well-known error codes the upstream returns and what they mean.
# Kept as guidance for agents reading the JSON error output.
ERROR_GUIDANCE = {
    "UNAUTHORIZED": "The API key is missing or invalid. Check SEELE_API_KEY.",
    "SUBSCRIPTION_REQUIRED": (
        "This model, engine, or generation_model requires an active subscription. "
        "Retry with Seele03-flash and a non-subscription engine if appropriate."
    ),
    "JOB_ALREADY_PROCESSING": "The job is still generating. Wait for it to finish before calling continue.",
    # Legacy alias: keep guidance readable if an older backend/proxy returns it.
    "GAME_ALREADY_PROCESSING": "The job is still generating. Wait for it to finish before calling continue.",
    "UPSTREAM_INVALID_RESPONSE": "Check the original job before taking further action.",
}

TERMINAL_STATUSES = {"finished", "failed", "error", "cancelled", "canceled"}


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

def emit(obj: Any) -> None:
    """Write a structured result to stdout as a single JSON line."""
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.stdout.write("\n")
    sys.stdout.flush()


def log(msg: str) -> None:
    """Write progress information to stderr (does not pollute stdout JSON)."""
    sys.stderr.write(f"[seele] {msg}\n")
    sys.stderr.flush()


def fail(code: str, message: str, exit_code: int = 1, **extra: Any) -> None:
    """Emit a structured error to stdout and exit."""
    payload = {"ok": False, "error": {"code": code, "message": message}}
    if code in ERROR_GUIDANCE:
        payload["error"]["guidance"] = ERROR_GUIDANCE[code]
    if extra:
        payload.update(extra)
    emit(payload)
    sys.exit(exit_code)


# ---------------------------------------------------------------------------
# HTTP layer
# ---------------------------------------------------------------------------

class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, body: Any = None):
        self.status = status
        self.code = code
        self.message = message
        self.body = body
        super().__init__(f"{status} {code}: {message}")


def _api_key() -> str:
    key = os.environ.get(ENV_API_KEY_PRIMARY) or os.environ.get(ENV_API_KEY_FALLBACK)
    if not key:
        fail(
            "MISSING_API_KEY",
            f"Set {ENV_API_KEY_PRIMARY} (or {ENV_API_KEY_FALLBACK}) to your Seele API key. "
            "Get one at: https://www.seeles.ai/tools/api "
            '(click the "Get API Key" button).',
        )
    return key


def _base_url() -> str:
    return os.environ.get(ENV_BASE_URL, DEFAULT_BASE_URL).rstrip("/")


def _request(
    method: str,
    path: str,
    *,
    json_body: dict | None = None,
    raw_body: bytes | None = None,
    extra_headers: dict | None = None,
    absolute_url: str | None = None,
    expect_json: bool = True,
) -> Any:
    """
    Perform an HTTP request and return parsed JSON (or raw bytes if expect_json=False).
    Raises ApiError on non-2xx responses from the Seele API.
    """
    url = absolute_url if absolute_url else f"{_base_url()}{path}"
    headers = {"Accept": "application/json", "User-Agent": "seele-client/2.0"}
    if absolute_url is None:
        # Only send our Bearer token to the Seele API, never to presigned upload URLs.
        headers["Authorization"] = f"Bearer {_api_key()}"
    if json_body is not None:
        data = json.dumps(json_body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    elif raw_body is not None:
        data = raw_body
    else:
        data = None
    if extra_headers:
        headers.update(extra_headers)

    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read()
            if not expect_json:
                return body
            if not body:
                return None
            return json.loads(body.decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            with e:
                parsed = json.loads(e.read().decode("utf-8"))
        except (OSError, http.client.HTTPException, UnicodeDecodeError, json.JSONDecodeError):
            parsed = {}
        detail = _data(parsed).get("error")
        if isinstance(parsed, dict) and "error" in parsed:
            detail = parsed["error"]
        err = detail if isinstance(detail, dict) else {}
        raise ApiError(
            status=e.code,
            code=err.get("code") if isinstance(err.get("code"), str) else f"HTTP_{e.code}",
            message=err.get("message") or e.reason or "HTTP error",
            body={"error": err},
        ) from e
    except urllib.error.URLError as e:
        raise ApiError(0, "NETWORK_ERROR", "Could not reach the server.") from e
    except (OSError, http.client.HTTPException, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise ApiError(0, "INVALID_RESPONSE", "Could not read a complete response.") from e


# ---------------------------------------------------------------------------
# Normalization and local history
# ---------------------------------------------------------------------------

def _data(resp: Any) -> dict:
    if isinstance(resp, dict) and isinstance(resp.get("data"), dict):
        return resp["data"]
    if isinstance(resp, dict):
        return resp
    return {}


def _artifact_urls(data: dict) -> list[str]:
    urls: list[str] = []
    for artifact in data.get("artifacts") or []:
        if isinstance(artifact, dict):
            for url in artifact.get("urls") or []:
                if isinstance(url, str):
                    urls.append(url)
    return urls


def _normalize_job(resp: Any) -> dict:
    """Return job data with legacy aliases, or an empty dict for an invalid envelope."""
    if not isinstance(resp, dict) or resp.get("ok", True) is not True:
        return {}
    data = _data(resp)
    if data.get("meta") is not None and not isinstance(data["meta"], dict):
        return {}
    artifacts = data.get("artifacts")
    if artifacts is not None and (
        not isinstance(artifacts, list)
        or any(not isinstance(item, dict) or not isinstance(item.get("urls") or [], list)
               for item in artifacts)
    ):
        return {}
    job_id = data.get("job_id") or data.get("game_id")
    normalized = dict(data)
    if job_id:
        normalized["job_id"] = job_id
        # Compatibility alias for older agent workflows. Docs should teach job_id.
        normalized.setdefault("game_id", job_id)
    if "generation_status" in normalized and "status" not in normalized:
        normalized["status"] = normalized["generation_status"]
    if "status" in normalized:
        normalized.setdefault("generation_status", normalized["status"])
    if "current_operation" in normalized:
        normalized.setdefault("current_step", normalized["current_operation"])
    if normalized.get("artifacts"):
        normalized.setdefault("artifact_urls", _artifact_urls(normalized))
    return normalized


def _load_history() -> list[dict]:
    source = HISTORY_FILE if HISTORY_FILE.exists() else LEGACY_HISTORY_FILE
    if not source.exists():
        return []
    try:
        entries = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(entries, list):
        return []
    # Normalize older local rows if present.
    for e in entries:
        if isinstance(e, dict) and "job_id" not in e and e.get("game_id"):
            e["job_id"] = e["game_id"]
    return [e for e in entries if isinstance(e, dict)]


def _save_history(entries: list[dict]) -> None:
    try:
        HISTORY_FILE.write_text(
            json.dumps(entries[:HISTORY_MAX_ENTRIES], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as e:
        log(f"warning: could not persist history to {HISTORY_FILE}: {e}")


def _record_submission(args: argparse.Namespace, data: dict) -> None:
    job_id = data["job_id"]
    entries = _load_history()
    entry = next((e for e in entries if e.get("job_id") == job_id), None)
    replay = data.get("already_started")
    if entry is None:
        entry = {"job_id": job_id, "game_id": job_id, "last_status": "unknown"}
        entries.insert(0, entry)
    elif replay or args.command == "create":
        # A creation receipt can arrive long after the user has edited the project.
        return

    if not replay:
        timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if args.command == "continue":
            steps = entry.setdefault("iterations", [])
            if not isinstance(steps, list):
                log("warning: skipping update to invalid local history")
                return
            step_id = data.get("step_id")
            for step in steps:
                if not isinstance(step, dict):
                    continue
                if step_id and step_id == step.get("step_id"):
                    return
                if args.operation_id and args.operation_id == step.get("operation_id"):
                    return
            steps.append({
                "prompt": args.prompt, "model": args.model, "generation_model": args.generation_model,
                "step_id": step_id, "operation_id": args.operation_id, "at": timestamp,
            })
        else:
            entry.update(prompt=args.prompt, engine=args.engine, model=args.model, created_at=timestamp)
            if args.generation_model:
                entry["generation_model"] = args.generation_model
        entry["last_status"] = "processing"

    platform_url = (data.get("meta") or {}).get("platform_url")
    if platform_url:
        entry["platform_url"] = platform_url
    _save_history(entries)


def _update_job_status(job_id: str, status: str, extra: dict | None = None) -> None:
    entries = _load_history()
    for e in entries:
        if e.get("job_id") == job_id or e.get("game_id") == job_id:
            e["job_id"] = job_id
            e.setdefault("game_id", job_id)
            e["last_status"] = status
            e["last_checked_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            if extra:
                e.update({k: v for k, v in extra.items() if v is not None})
            break
    _save_history(entries)


def _job_id_arg(args: argparse.Namespace) -> str:
    return getattr(args, "job_id")


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def _submission_failed(args: argparse.Namespace, exc: ApiError) -> NoReturn:
    error = {"code": exc.code, "message": exc.message}
    detail = exc.body.get("error", {}) if isinstance(exc.body, dict) else {}
    if args.command == "continue":
        error["project_id"] = args.job_id
    if args.operation_id:
        error["operation_id"] = args.operation_id
    for field in ("project_id", "operation_id", "retryable"):
        if detail.get(field) is not None:
            error.setdefault(field, detail[field])

    if exc.code in ERROR_GUIDANCE:
        error["guidance"] = ERROR_GUIDANCE[exc.code]
    if exc.status == 0 or exc.status >= 500 or exc.code == "OPERATION_PENDING":
        error["retryable"] = False
        error["guidance"] = "The request may have been accepted. Check its status. Do not resubmit."
    elif exc.code in {"INSUFFICIENT_KOIN", "CONFIRM_RESUME"}:
        error["retryable"] = False
        for field in ("balance", "required_koin", "shortfall_koin", "action"):
            if field in detail:
                error[field] = detail[field]
        if exc.code == "INSUFFICIENT_KOIN" and detail.get("action_url"):
            error["action_url"] = detail["action_url"]
        error["guidance"] = "Resume only after explicit confirmation with the same ID and inputs."
    elif exc.code in {"JOB_ALREADY_PROCESSING", "GAME_ALREADY_PROCESSING"}:
        error["guidance"] = "Check the original project before sending another step."
    emit({"ok": False, "error": error})
    sys.exit(2)


def _submit(args: argparse.Namespace, path: str, body: dict) -> dict:
    """Only the jobs API gets the client marker and optional retry identity."""
    headers = {"X-Seele-Client": "seele-mcp"}
    if args.operation_id is not None:
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", args.operation_id):
            fail("INVALID_OPERATION_ID", "Use a UUID for the operation ID.", exit_code=2)
        headers["Idempotency-Key"] = args.operation_id
    if args.resume:
        if not args.operation_id:
            fail("INVALID_OPERATION_ID", "Resume requires the original operation ID.", exit_code=2)
        body["resume"] = True
    try:
        resp = _request("POST", path, json_body=body, extra_headers=headers)
    except ApiError as exc:
        if exc.code != "INVALID_RESPONSE":
            _submission_failed(args, exc)
        resp = None

    # Neither an HTTP 2xx nor the job ID in the URL confirms a paid step.
    data = _normalize_job(resp)
    job_id = data.get("job_id")
    if (
        not isinstance(job_id, str) or not job_id.strip()
        or (args.command == "continue" and job_id != args.job_id)
        or data.get("error") or resp.get("error")
    ):
        _submission_failed(args, ApiError(
            0, "SUBMISSION_STATUS_UNKNOWN", "No valid submission receipt was received.",
        ))
    return data


def cmd_submit(args: argparse.Namespace) -> None:
    body: dict[str, Any] = {
        "prompt": args.prompt,
        "model": args.model,
    }
    if args.engine:
        body["engine"] = args.engine
    if args.generation_model:
        body["generation_model"] = args.generation_model
    if args.file_ids:
        body["file_ids"] = args.file_ids

    path = "/jobs"
    if args.command == "continue":
        if not args.job_id.strip():
            fail("INVALID_JOB_ID", "Continue requires a project ID.", exit_code=2)
        path = f"/jobs/{args.job_id}/steps"
    data = _submit(args, path, body)
    job_id = data["job_id"]
    _record_submission(args, data)
    log(f"received {'existing' if data.get('already_started') else 'new'} job receipt for {job_id}")

    if args.wait:
        _wait_and_emit(
            job_id,
            interval=args.interval,
            timeout=args.timeout,
            initial_payload=data,
        )
    else:
        emit({"ok": True, "data": data})


def _read_job(job_id: str) -> dict:
    try:
        resp = _request("GET", f"/jobs/{job_id}")
    except ApiError as e:
        fail(e.code, e.message, exit_code=2, job_id=job_id, game_id=job_id)
    data = _normalize_job(resp)
    status = data.get("status")
    if not isinstance(status, str) or not status or data.get("job_id", job_id) != job_id:
        fail("INVALID_RESPONSE", "Check the same job again with status or wait.",
             exit_code=2, job_id=job_id, game_id=job_id)
    return data


def cmd_status(args: argparse.Namespace) -> None:
    job_id = _job_id_arg(args)
    data = _read_job(job_id)
    status = data["status"]
    _update_job_status(job_id, status, extra={
        "platform_url": (data.get("meta") or {}).get("platform_url"),
        "summary": data.get("summary"),
        "artifact_urls": data.get("artifact_urls"),
    })
    emit({"ok": True, "data": data})


def cmd_wait(args: argparse.Namespace) -> None:
    _wait_and_emit(
        _job_id_arg(args),
        interval=args.interval,
        timeout=args.timeout,
        initial_payload=None,
    )


def _wait_and_emit(
    job_id: str,
    *,
    interval: int,
    timeout: int,
    initial_payload: dict | None,
) -> None:
    """
    Poll GET /jobs/{job_id} until finished or another terminal status, or until timeout.

    Timeout is NOT treated as failure: the caller can resume later by calling
    `status` or `wait` again with the same job_id.
    """
    deadline = time.time() + timeout
    last_operation = None
    attempts = 0

    while True:
        attempts += 1
        data = _read_job(job_id)
        status = data["status"]
        # The API keeps status "finished" for a failed step and describes the failure in "error".
        if status == "finished" and data.get("error"):
            status = "failed"

        if status == "finished":
            _update_job_status(job_id, "finished", extra={
                "platform_url": (data.get("meta") or {}).get("platform_url"),
                "summary": data.get("summary"),
                "total_koin": data.get("total_koin"),
                "artifact_urls": data.get("artifact_urls"),
            })
            log(f"job {job_id} finished after {attempts} poll(s)")
            result = {
                "ok": True,
                "status": "finished",
                "data": data,
            }
            if initial_payload:
                result["create_response"] = initial_payload
            emit(result)
            return

        if status in TERMINAL_STATUSES and status != "processing":
            _update_job_status(job_id, status or "unknown", extra={
                "platform_url": (data.get("meta") or {}).get("platform_url"),
            })
            fail("JOB_TERMINAL_STATUS", f"job ended with status={status}", exit_code=2, job_id=job_id, data=data)

        operation = data.get("current_operation") or data.get("current_step")
        if operation and operation != last_operation:
            log(f"job {job_id} progress: {operation}")
            last_operation = operation

        if time.time() >= deadline:
            _update_job_status(job_id, "processing", extra={
                "last_operation": last_operation,
                "platform_url": (data.get("meta") or {}).get("platform_url"),
            })
            log(f"job {job_id} still processing after {timeout}s; stopping polling")
            emit({
                "ok": True,
                "status": "timeout",
                "job_id": job_id,
                "game_id": job_id,
                "last_known_operation": last_operation,
                "message": (
                    f"Job is still generating after {timeout} seconds. "
                    "This is not a failure — generation may simply take longer. "
                    f"Resume polling later with: seele_client.py wait {job_id}"
                ),
                "data": data,
            })
            return

        # Sleep but cap the wait to not overshoot the deadline.
        remaining = deadline - time.time()
        time.sleep(min(interval, max(remaining, 1)))


def cmd_upload(args: argparse.Namespace) -> None:
    path = Path(args.path)
    if not path.exists() or not path.is_file():
        fail("FILE_NOT_FOUND", f"No file at {path}", exit_code=2)

    size = path.stat().st_size
    if size == 0:
        fail("INVALID_FILE", "File is empty.", exit_code=2)
    if size > MAX_UPLOAD_SIZE_BYTES:
        fail(
            "FILE_TOO_LARGE",
            f"File is {size} bytes; upload limit is {MAX_UPLOAD_SIZE_BYTES} bytes (25 MiB).",
            exit_code=2,
        )

    content_type = args.content_type or mimetypes.guess_type(path.name)[0] or "application/octet-stream"

    # Step 1: ask the API for a presigned upload URL.
    try:
        resp = _request("POST", "/files", json_body={
            "filename": path.name,
            "content_type": content_type,
            "size": size,
        })
    except ApiError as e:
        fail(e.code, e.message, exit_code=2)

    data = _data(resp)
    file_id = data.get("file_id")
    upload_url = data.get("upload_url") or data.get("url")
    upload_headers = data.get("upload_headers") or data.get("headers") or {}
    if not file_id or not upload_url:
        fail("UNEXPECTED_RESPONSE", f"upload init returned unexpected payload: {resp}", exit_code=2)

    # Step 2: PUT the raw bytes to the presigned URL. No Bearer header here —
    # the presigned URL already carries its own authorization.
    log(f"uploading {size} bytes to presigned URL")
    raw = path.read_bytes()
    try:
        _request(
            "PUT",
            "",
            raw_body=raw,
            extra_headers=upload_headers,
            absolute_url=upload_url,
            expect_json=False,
        )
    except ApiError as e:
        fail("UPLOAD_FAILED", f"PUT to presigned URL failed: {e.message}", exit_code=2)

    log(f"uploaded file {path.name} as file_id={file_id}")
    emit({
        "ok": True,
        "data": {
            "file_id": file_id,
            "filename": path.name,
            "content_type": content_type,
            "size": size,
        },
    })


def cmd_recent(args: argparse.Namespace) -> None:
    entries = _load_history()[: args.limit]
    emit({"ok": True, "data": {"jobs": entries, "history_file": str(HISTORY_FILE)}})


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parse_file_ids(val: str | None) -> list[str]:
    if not val:
        return []
    return [x.strip() for x in val.split(",") if x.strip()]


def _add_common_generation_args(parser: argparse.ArgumentParser, *, include_engine: bool) -> None:
    parser.add_argument("--operation-id", help="Stable UUID for this request, reused on retries.")
    parser.add_argument("--resume", action="store_true",
                        help="Resume the original paused request after explicit user confirmation.")
    parser.add_argument("--model", default=DEFAULT_MODEL, choices=MODEL_CHOICES,
                        help=f"Seele model (default: {DEFAULT_MODEL}).")
    if include_engine:
        parser.add_argument("--engine", default="threejs", choices=ENGINE_CHOICES,
                            help="Generation engine (default: threejs; unreal requires subscription).")
    else:
        parser.add_argument("--engine", default=None, choices=ENGINE_CHOICES,
                            help="Optional engine override for the new step; unreal requires subscription.")
    parser.add_argument("--generation-model", default=None,
                        help="Optional provider/backend generation model passed through to the v2 API.")
    parser.add_argument("--file-ids", type=_parse_file_ids, default=[],
                        help="Optional comma-separated reference file IDs from `upload`.")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="seele_client.py",
        description="Client for the Seele game-generation v2 jobs API.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    # create
    c = sub.add_parser("create", help="Create a new game-generation job.")
    c.add_argument("--prompt", required=True, help="Game description prompt.")
    _add_common_generation_args(c, include_engine=True)
    c.add_argument("--wait", action="store_true",
                   help="Block and poll until the job finishes.")
    c.add_argument("--interval", type=int, default=DEFAULT_POLL_INTERVAL_SECONDS,
                   help=f"Polling interval in seconds (default: {DEFAULT_POLL_INTERVAL_SECONDS}).")
    c.add_argument("--timeout", type=int, default=DEFAULT_POLL_TIMEOUT_SECONDS,
                   help=f"Polling timeout in seconds (default: {DEFAULT_POLL_TIMEOUT_SECONDS}).")
    c.set_defaults(func=cmd_submit)

    # status
    s = sub.add_parser("status", help="One-shot status check for a job.")
    s.add_argument("job_id", help="Job ID returned by create. Legacy game_id values are accepted if identical.")
    s.set_defaults(func=cmd_status)

    # wait
    w = sub.add_parser("wait", help="Poll a job until it finishes or times out.")
    w.add_argument("job_id", help="Job ID returned by create. Legacy game_id values are accepted if identical.")
    w.add_argument("--interval", type=int, default=DEFAULT_POLL_INTERVAL_SECONDS)
    w.add_argument("--timeout", type=int, default=DEFAULT_POLL_TIMEOUT_SECONDS)
    w.set_defaults(func=cmd_wait)

    # continue
    co = sub.add_parser("continue", help="Continue/modify an existing finished job by adding a step.")
    co.add_argument("job_id", help="Job ID returned by create. Legacy game_id values are accepted if identical.")
    co.add_argument("--prompt", required=True)
    _add_common_generation_args(co, include_engine=False)
    co.add_argument("--wait", action="store_true")
    co.add_argument("--interval", type=int, default=DEFAULT_POLL_INTERVAL_SECONDS)
    co.add_argument("--timeout", type=int, default=DEFAULT_POLL_TIMEOUT_SECONDS)
    co.set_defaults(func=cmd_submit)

    # upload
    u = sub.add_parser("upload", help="Upload a local file and return its file_id.")
    u.add_argument("path", help="Path to the local file to upload.")
    u.add_argument("--content-type", default=None,
                   help="Override MIME type (auto-detected if omitted).")
    u.set_defaults(func=cmd_upload)

    # recent
    r = sub.add_parser("recent", help="List recently created jobs from local history.")
    r.add_argument("--limit", type=int, default=10)
    r.set_defaults(func=cmd_recent)

    return p


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
