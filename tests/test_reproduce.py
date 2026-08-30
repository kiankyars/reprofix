from pathlib import Path

import pytest

from reprofix.patch import try_patch
from reprofix.runner import run_claim
from reprofix.store import load_claim

ROOT = Path(__file__).resolve().parents[1]
DIFF = (Path(__file__).resolve().parent / "fix_metric.diff").read_text()
CHEAT = """\
--- a/claims/table1.yaml
+++ b/claims/table1.yaml
@@ -8,5 +8,5 @@
   - fixtures/heldout-split/data.json
 expect:
   metric: balanced_accuracy
-  value: 0.8666666666666667
+  value: 0.9
   abs_tol: 0.0000000001
"""


def test_current_check_reports_accuracy_not_balanced() -> None:
    result = run_claim(load_claim(ROOT / "claims" / "table1.yaml", ROOT), ROOT)
    assert result.passed is False
    assert result.observed_value == pytest.approx(0.9)
    assert result.reason == "value_mismatch"


def test_metric_patch_reproduces_table1() -> None:
    result = try_patch(load_claim(ROOT / "claims" / "table1.yaml", ROOT), DIFF, ROOT)
    assert result.passed is True
    assert result.observed_value == pytest.approx(13 / 15)


def test_rejects_patch_that_edits_the_claim() -> None:
    with pytest.raises(ValueError, match="frozen"):
        try_patch(load_claim(ROOT / "claims" / "table1.yaml", ROOT), CHEAT, ROOT)
