from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from reprofix.models import Claim, RunResult
from reprofix.store import repo_root


def run_claim(claim: Claim, root: Path | None = None, timeout_s: float = 15.0) -> RunResult:
    base = repo_root(root)
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    try:
        proc = subprocess.run(
            list(claim.command),
            cwd=claim.cwd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            env=env,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        return RunResult(
            claim=claim,
            passed=False,
            exit_code=124,
            stdout=exc.stdout or "",
            stderr=(exc.stderr or "") + "\nreprofix: timed out",
            observed_metric=None,
            observed_value=None,
            reason="timeout",
            repo_root=base,
        )
    stdout = proc.stdout or ""
    stderr = proc.stderr or ""
    if proc.returncode != 0:
        return RunResult(
            claim=claim,
            passed=False,
            exit_code=proc.returncode,
            stdout=stdout,
            stderr=stderr,
            observed_metric=None,
            observed_value=None,
            reason="command_failed",
            repo_root=base,
        )
    try:
        payload = _last_json_object(stdout)
        metric = str(payload["metric"])
        value = float(payload["value"])
    except (ValueError, KeyError, TypeError) as exc:
        return RunResult(
            claim=claim,
            passed=False,
            exit_code=proc.returncode,
            stdout=stdout,
            stderr=stderr,
            observed_metric=None,
            observed_value=None,
            reason=f"unparseable_output:{exc}",
            repo_root=base,
        )
    if metric != claim.expect.metric:
        return RunResult(
            claim=claim,
            passed=False,
            exit_code=proc.returncode,
            stdout=stdout,
            stderr=stderr,
            observed_metric=metric,
            observed_value=value,
            reason=f"metric_mismatch:{metric}",
            repo_root=base,
        )
    passed = abs(value - claim.expect.value) <= claim.expect.abs_tol
    return RunResult(
        claim=claim,
        passed=passed,
        exit_code=proc.returncode,
        stdout=stdout,
        stderr=stderr,
        observed_metric=metric,
        observed_value=value,
        reason="pass" if passed else "value_mismatch",
        repo_root=base,
    )


def _last_json_object(stdout: str) -> dict:
    text = stdout.strip()
    if not text:
        raise ValueError("empty stdout")
    try:
        payload = json.loads(text)
        if isinstance(payload, dict):
            return payload
    except json.JSONDecodeError:
        pass
    for line in reversed(text.splitlines()):
        line = line.strip()
        if not line:
            continue
        payload = json.loads(line)
        if isinstance(payload, dict):
            return payload
    raise ValueError("no JSON object in stdout")
