"""
R44-T028 checker — exercise 75: moving_average edge cases and failure modes.

Extracts the actual published solution from the generated markdown
(100_Numpy_exercises_with_solutions.md), runs it via subprocess, asserts
the fixture result, the oversized-window policy (ValueError), and the
empty-result contrast between the cumsum and sliding_window_view
implementations.

Exits non-zero on any assertion failure or subprocess error.
"""

import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
MD_FILE = REPO_ROOT / "100_Numpy_exercises_with_solutions.md"

# ---------------------------------------------------------------------------
# 1. Extract the actual published code from the generated markdown
# ---------------------------------------------------------------------------
assert MD_FILE.exists(), f"Generated markdown not found: {MD_FILE}"
md_text = MD_FILE.read_text(encoding="utf-8")

pattern = re.compile(
    r"#### 75\. How to compute averages.*?```python\n(.*?)```",
    re.DOTALL,
)
match = pattern.search(md_text)
assert match, "Exercise 75 code block not found in the generated markdown."
published_code = match.group(1)

# ---------------------------------------------------------------------------
# 2. Run the published code (it defines moving_average; prints for n=3)
# ---------------------------------------------------------------------------
result = subprocess.run(
    [sys.executable, "-c", "import numpy as np\n" + published_code],
    capture_output=True,
    text=True,
)
if result.returncode != 0:
    print("FAIL — published code raised an error:")
    print(result.stderr)
    sys.exit(result.returncode)

print("=== Published code ran OK (n=3 over np.arange(20)) ===")
print(result.stdout.strip()[:200], "...")

# ---------------------------------------------------------------------------
# 3. Execute the extracted moving_average definition in this process
#    (exec the published function body — no retyped copy)
# ---------------------------------------------------------------------------
namespace = {"np": np}
# Extract just the def ... up to the Z = np.arange(20) line
def_block = re.search(r"def moving_average.*?\n(?=Z = np\.arange)", published_code, re.DOTALL)
assert def_block, "moving_average definition not found in published code."
exec(def_block.group(0), namespace)
moving_average = namespace["moving_average"]

# --- Fixture: [1,2,3,4,5] with window 3 → [2, 3, 4] ---
a = np.array([1, 2, 3, 4, 5])
expected = np.array([2.0, 3.0, 4.0])
actual = moving_average(a, n=3)
np.testing.assert_allclose(
    actual, expected, rtol=1e-12, atol=0.0,
    err_msg=f"Fixture: moving_average([1..5], 3) should be [2,3,4], got {actual}",
)
assert actual.shape == (3,), f"Fixture shape should be (3,), got {actual.shape}"
print("Fixture [1,2,3,4,5], n=3 → [2. 3. 4.]  PASS")

# --- Intermediate state of the cumsum algorithm (type/shape contrast) ---
cum = np.cumsum(a, dtype=float)
np.testing.assert_allclose(cum, [1, 3, 6, 10, 15], rtol=1e-12, atol=0.0)
ret = cum.copy()
ret[3:] = ret[3:] - ret[:-3]
np.testing.assert_allclose(ret, [1, 3, 6, 9, 12], rtol=1e-12, atol=0.0)
final = ret[2:] / 3
np.testing.assert_allclose(final, [2.0, 3.0, 4.0], rtol=1e-12, atol=0.0)
print("Intermediate states cumsum→subtract→divide  PASS")

# --- Policy: oversized window rejected with ValueError ---
oversized_ok = False
try:
    moving_average(a, n=7)  # n > len(a)
except ValueError:
    oversized_ok = True
assert oversized_ok, (
    "FAIL — oversized window (n=7 on len 5) must raise ValueError under the stated policy"
)
print("Oversized window (n=7, len=5) → ValueError  PASS")

# --- Policy: n=0 rejected ---
zero_ok = False
try:
    moving_average(a, n=0)
except (ValueError, ZeroDivisionError):
    zero_ok = True
assert zero_ok, "FAIL — n=0 must raise (ValueError under the guard, or ZeroDivisionError)"
print("Zero window (n=0) rejected  PASS")

# --- Contrast: the RAW cumsum algorithm (without the guard) silently
#     returns [] for oversized windows — this is the documented failure ---
def raw_cumsum_ma(a, n):
    ret = np.cumsum(a, dtype=float)
    ret[n:] = ret[n:] - ret[:-n]
    return ret[n - 1:] / n

silent = raw_cumsum_ma(a, 7)
assert isinstance(silent, np.ndarray) and silent.size == 0, (
    f"FAIL — raw cumsum version should silently return empty for n=7, got {silent}"
)
print("Raw cumsum without guard: n=7 → [] (silent empty result)  PASS")

# --- Contrast: sliding_window_view raises ValueError for the same input ---
from numpy.lib.stride_tricks import sliding_window_view
swv_err = False
try:
    sliding_window_view(a, window_shape=7)
except ValueError:
    swv_err = True
assert swv_err, (
    "FAIL — sliding_window_view must raise ValueError when window > array length"
)
print("sliding_window_view: window=7 on len 5 → ValueError  PASS")

# --- Deliberate wrong-result guard: [1,2,3,4,5] n=3 must NOT be [3,4,5] ---
wrong = np.array([3.0, 4.0, 5.0])
assert not np.allclose(actual, wrong, rtol=1e-12, atol=0.0), (
    "FAIL — deliberate wrong result [3,4,5] matched"
)
print("Wrong-result guard ([3,4,5] rejected)  PASS")

# ---------------------------------------------------------------------------
# 4. Save evidence
# ---------------------------------------------------------------------------
evidence = {
    "python_version": sys.version,
    "numpy_version": np.__version__,
    "platform": platform.platform(),
    "source_file": str(MD_FILE),
    "published_code": published_code,
    "fixture": {
        "input": [1, 2, 3, 4, 5],
        "n": 3,
        "expected": [2.0, 3.0, 4.0],
        "actual": actual.tolist(),
    },
    "intermediate_states": {
        "cumsum": [1, 3, 6, 10, 15],
        "after_subtraction": [1, 3, 6, 9, 12],
        "divided": [2.0, 3.0, 4.0],
    },
    "failure_cases": {
        "oversized_window_raw": "returns [] silently (no error)",
        "oversized_window_guarded": "ValueError with policy message",
        "n_zero": "rejected (ValueError/ZeroDivisionError)",
        "sliding_window_view_oversized": "ValueError (unlike cumsum)",
    },
    "assertions": [
        "fixture [1..5] n=3 → [2,3,4] (rtol=1e-12)              PASS",
        "intermediate cumsum states verified                      PASS",
        "oversized window raises ValueError under policy         PASS",
        "n=0 rejected                                            PASS",
        "raw cumsum returns [] silently (documented failure)      PASS",
        "sliding_window_view raises ValueError on same input     PASS",
        "wrong-result guard ([3,4,5]) fired                      PASS",
    ],
}
evidence_path = Path(__file__).parent / "evidence.json"
evidence_path.write_text(json.dumps(evidence, indent=2))
print(f"\nEvidence saved to {evidence_path}")
print("All assertions passed.")
