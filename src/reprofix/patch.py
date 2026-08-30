from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from reprofix.gate import assert_frozen_unchanged, frozen_fingerprint
from reprofix.models import Claim, RunResult
from reprofix.runner import run_claim
from reprofix.store import repo_root


def try_patch(claim: Claim, diff: str, root: Path | None = None) -> RunResult:
    if not diff.strip():
        raise ValueError("empty patch")
    base = repo_root(root)
    before = frozen_fingerprint(claim, base)
    with tempfile.TemporaryDirectory(prefix="reprofix-") as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(base, work, ignore=shutil.ignore_patterns(".venv", ".git", "__pycache__"))
        subprocess.run(["git", "init"], cwd=work, capture_output=True, check=True)
        applied = subprocess.run(
            ["git", "apply"],
            cwd=work,
            input=diff,
            capture_output=True,
            text=True,
            check=False,
        )
        if applied.returncode != 0:
            raise ValueError(applied.stderr.strip() or applied.stdout.strip() or "git apply failed")
        work_claim = Claim(
            id=claim.id,
            title=claim.title,
            source=claim.source,
            command=claim.command,
            cwd=work / claim.cwd.relative_to(base),
            frozen_paths=tuple(work / path.relative_to(base) for path in claim.frozen_paths),
            expect=claim.expect,
            path=work / claim.path.relative_to(base),
        )
        assert_frozen_unchanged(work_claim, work, before)
        return run_claim(work_claim, work)


def apply_patch(claim: Claim, diff: str, root: Path | None = None) -> RunResult:
    trial = try_patch(claim, diff, root)
    if not trial.passed:
        raise ValueError(f"refusing to apply a patch that still fails: {trial.reason}")
    base = repo_root(root)
    before = frozen_fingerprint(claim, base)
    applied = subprocess.run(
        ["git", "apply"],
        cwd=base,
        input=diff,
        capture_output=True,
        text=True,
        check=False,
    )
    if applied.returncode != 0:
        raise ValueError(applied.stderr.strip() or "git apply failed")
    assert_frozen_unchanged(claim, base, before)
    result = run_claim(claim, base)
    if not result.passed:
        raise ValueError("patch applied but claim still fails")
    return result
