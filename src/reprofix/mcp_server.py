from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from reprofix.patch import apply_patch, try_patch
from reprofix.runner import run_claim
from reprofix.serialize import result_to_dict
from reprofix.store import default_claim

mcp = FastMCP(
    "reprofix",
    instructions=(
        "Execute the frozen Table 1 claim. Never edit claims/ or fixtures/heldout-split/data.json. "
        "If the run fails, propose a unified diff against scoring code only, call try_patch, "
        "and stop. apply_patch is irreversible and needs a human."
    ),
)


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False})
def run_table1() -> dict:
    """Run the frozen Table 1 balanced-accuracy claim in a subprocess."""
    return result_to_dict(run_claim(default_claim()))


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False})
def try_patch_tool(diff: str) -> dict:
    """Apply a unified diff in a temporary copy and re-run. Does not write the repo."""
    return result_to_dict(try_patch(default_claim(), diff))


@mcp.tool(
    name="apply_patch",
    annotations={"readOnlyHint": False, "destructiveHint": True, "openWorldHint": False},
)
def apply_patch_tool(diff: str) -> dict:
    """Write a patch that already passed try_patch. Frozen claim and data files must be unchanged."""
    return result_to_dict(apply_patch(default_claim(), diff))


def serve_mcp(port: int = 8788) -> None:
    mcp.settings.host = "127.0.0.1"
    mcp.settings.port = port
    mcp.run(transport="streamable-http")
