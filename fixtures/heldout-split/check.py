import json
from pathlib import Path

data = json.loads(Path("data.json").read_text())
y_true = data["y_true"]
y_pred = data["y_pred"]
n = len(y_true)
hits = sum(int(t == p) for t, p in zip(y_true, y_pred, strict=True))
print(json.dumps({"metric": "balanced_accuracy", "value": hits / n}))
