from __future__ import annotations

import argparse
import json
import sys

from reprofix.patch import apply_patch, try_patch
from reprofix.runner import run_claim
from reprofix.serialize import result_to_dict
from reprofix.store import default_claim


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="reprofix")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run", help="execute the frozen claim")
    trial = sub.add_parser("try-patch", help="apply a diff in a temp copy and re-run; does not write the repo")
    trial.add_argument("diff", help="unified diff file; use - for stdin")
    apply_p = sub.add_parser("apply-patch", help="write a patch that already passes try-patch")
    apply_p.add_argument("diff")
    sub.add_parser("serve", help="operator UI")
    mcp_p = sub.add_parser("mcp", help="MCP endpoint for TrueForge")
    mcp_p.add_argument("--port", type=int, default=8788)

    args = parser.parse_args(argv)
    claim = default_claim()
    if args.cmd == "run":
        result = run_claim(claim)
        json.dump(result_to_dict(result), sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0 if result.passed else 2
    if args.cmd == "try-patch":
        result = try_patch(claim, _read_diff(args.diff))
        json.dump(result_to_dict(result), sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0 if result.passed else 2
    if args.cmd == "apply-patch":
        result = apply_patch(claim, _read_diff(args.diff))
        json.dump(result_to_dict(result), sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0 if result.passed else 2
    if args.cmd == "serve":
        from reprofix.web import serve

        serve()
        return 0
    if args.cmd == "mcp":
        try:
            from reprofix.mcp_server import serve_mcp
        except ModuleNotFoundError:
            sys.stderr.write("MCP extra missing. Install with: uv sync --extra mcp\n")
            return 1
        serve_mcp(args.port)
        return 0
    raise AssertionError(args.cmd)


def _read_diff(spec: str) -> str:
    if spec == "-":
        return sys.stdin.read()
    return open(spec, encoding="utf-8").read()


if __name__ == "__main__":
    raise SystemExit(main())
