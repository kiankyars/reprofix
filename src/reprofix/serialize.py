from __future__ import annotations

from reprofix.models import RunResult


def result_to_dict(result: RunResult) -> dict:
    claim = result.claim
    return {
        "passed": result.passed,
        "reason": result.reason,
        "exit_code": result.exit_code,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "observed_metric": result.observed_metric,
        "observed_value": result.observed_value,
        "repo_root": str(result.repo_root),
        "claim": {
            "id": claim.id,
            "title": claim.title,
            "source": claim.source,
            "command": list(claim.command),
            "cwd": str(claim.cwd),
            "expect_metric": claim.expect.metric,
            "expect_value": claim.expect.value,
            "abs_tol": claim.expect.abs_tol,
            "frozen_paths": [str(path) for path in claim.frozen_paths],
        },
    }
