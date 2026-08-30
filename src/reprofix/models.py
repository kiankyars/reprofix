from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Expectation:
    metric: str
    value: float
    abs_tol: float


@dataclass(frozen=True)
class Claim:
    id: str
    title: str
    source: str
    command: tuple[str, ...]
    cwd: Path
    frozen_paths: tuple[Path, ...]
    expect: Expectation
    path: Path


@dataclass(frozen=True)
class RunResult:
    claim: Claim
    passed: bool
    exit_code: int
    stdout: str
    stderr: str
    observed_metric: str | None
    observed_value: float | None
    reason: str
    repo_root: Path
