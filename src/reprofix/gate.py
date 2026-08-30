from __future__ import annotations

import hashlib
from pathlib import Path

from reprofix.models import Claim


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_fingerprint(claim: Claim, root: Path) -> dict[str, str]:
    return {str(path.resolve().relative_to(root.resolve())): file_digest(path) for path in claim.frozen_paths}


def assert_frozen_unchanged(claim: Claim, root: Path, before: dict[str, str]) -> None:
    after = frozen_fingerprint(claim, root)
    if after != before:
        raise ValueError("patch modified a frozen claim or data file")
