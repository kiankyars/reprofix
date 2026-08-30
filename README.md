# ReproFix

`claims/table1.yaml` is a frozen number: balanced accuracy 0.8667 on a 20-example split. `fixtures/heldout-split/check.py` is supposed to compute that number from frozen `data.json`. It currently reports accuracy (0.90) under the balanced-accuracy key.

ReproFix runs the claim in a subprocess. A patch that still fails, or that touches the claim or the labels, is rejected. The model may change scoring code. It may not change what success means.

## Run

```sh
uv sync --extra dev --extra mcp
uv run pytest -q
uv run reprofix run                  # FAIL, observed 0.90
uv run reprofix serve                # http://127.0.0.1:8787
uv run reprofix mcp --port 8788
```

TrueForge: `npx @truefoundry/trueforge` → http://localhost:8790. Agent spec: `trueforge/agent.json`.

## Qodo Code Review Evidence

Substantive changes go through a PR. Direct pushes to `main` do not count.

- Representative PR: _added after first reviewed merge_
- What Qodo surfaced: _fill after the review thread exists_
- Follow-up review: same PR, second `/agentic_review`

## License

MIT
