from __future__ import annotations

from pathlib import Path

import yaml

from reprofix.models import Claim, Expectation


def repo_root(start: Path | None = None) -> Path:
    here = (start or Path.cwd()).resolve()
    for candidate in (here, *here.parents):
        if (candidate / "claims").is_dir() and (candidate / "fixtures").is_dir():
            return candidate
    raise FileNotFoundError("not inside a ReproFix repository")


def load_claim(path: Path, root: Path | None = None) -> Claim:
    base = repo_root(root)
    claim_path = path if path.is_absolute() else base / path
    payload = yaml.safe_load(claim_path.read_text())
    expect = payload["expect"]
    frozen = tuple((base / item).resolve() for item in payload["frozen_paths"])
    return Claim(
        id=str(payload["id"]),
        title=str(payload["title"]),
        source=str(payload["source"]),
        command=tuple(str(part) for part in payload["command"]),
        cwd=(base / str(payload["cwd"])).resolve(),
        frozen_paths=frozen,
        expect=Expectation(
            metric=str(expect["metric"]),
            value=float(expect["value"]),
            abs_tol=float(expect["abs_tol"]),
        ),
        path=claim_path.resolve(),
    )


def default_claim(root: Path | None = None) -> Claim:
    base = repo_root(root)
    return load_claim(base / "claims" / "table1.yaml", base)
