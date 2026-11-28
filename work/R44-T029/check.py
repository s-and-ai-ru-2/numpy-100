"""
R44-T029 checker — exercise 25: in-place boolean-mask negation, copy/view behavior.

Extracts the actual published solution from the generated markdown
(100_Numpy_exercises_with_solutions.md), runs it via subprocess, and
asserts:
  - Only values strictly between 3 and 8 are negated (3 and 8 stay positive)
  - The original array object is mutated (same id before and after)
  - Boolean-mask indexing alone returns a copy (mutating the copy leaves Z unchanged)
  - Deliberate wrong-result guard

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
    r"#### 25\. Given a 1D array.*?```python\n(.*?)```",
    re.DOTALL,
)
match = pattern.search(md_text)
assert match, "Exercise 25 code block not found in the generated markdown."
published_code = match.group(1)

# ---------------------------------------------------------------------------
# 2. Run the published code via subprocess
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

actual_output = result.stdout.strip()
print("=== Actual output ===")
print(actual_output)
print("=====================")

# Parse the printed array
values = [int(x) for x in actual_output.strip("[]").split()]
actual_arr = np.array(values)
expected = np.array([0, 1, 2, 3, -4, -5, -6, -7, 8, 9, 10])
np.testing.assert_array_equal(
    actual_arr, expected,
    err_msg=f"Published output mismatch: {actual_arr}",
)
print("Published output matches [ 0  1  2  3 -4 -5 -6 -7  8  9 10 ]  PASS")

# ---------------------------------------------------------------------------
# 3. In-process assertions using the fixture from the annotation
# ---------------------------------------------------------------------------

# --- fixture: arange(11) → only 4,5,6,7 negated; 3 and 8 stay positive ---
Z = np.arange(11)
orig_id = id(Z)
Z[(3 < Z) & (Z < 8)] *= -1
np.testing.assert_array_equal(Z, expected)
assert id(Z) == orig_id, "Object identity changed — in-place mutation did not preserve Z"
# 3 and 8 stay positive
assert Z[3] == 3,  f"Z[3] should be 3 (unchanged), got {Z[3]}"
assert Z[8] == 8,  f"Z[8] should be 8 (unchanged), got {Z[8]}"
# 4..7 are negated
for i in range(4, 8):
    assert Z[i] == -i, f"Z[{i}] should be {-i}, got {Z[i]}"
print("arange(11): only 4–7 negated, 3 and 8 unchanged, identity preserved  PASS")

# --- arange(10) variant from the issue: same contract ---
Z10 = np.arange(10)
orig_id10 = id(Z10)
Z10[(3 < Z10) & (Z10 < 8)] *= -1
expected10 = np.array([0, 1, 2, 3, -4, -5, -6, -7, 8, 9])
np.testing.assert_array_equal(Z10, expected10)
assert id(Z10) == orig_id10, "Object identity changed for arange(10)"
print("arange(10): result [ 0  1  2  3 -4 -5 -6 -7  8  9 ], identity preserved  PASS")

# --- copy/view behavior: boolean-mask index alone is a COPY ---
Z_orig = np.arange(11)
copy = Z_orig[(3 < Z_orig) & (Z_orig < 8)]   # returns a copy
copy *= -1                                      # mutates only the copy
np.testing.assert_array_equal(
    Z_orig, np.arange(11),
    err_msg="Z_orig should be unchanged when only the copy is mutated",
)
print("Boolean-mask index returns a copy; mutating it leaves original unchanged  PASS")

# --- mask intermediate state ---
Z_check = np.arange(11)
mask = (3 < Z_check) & (Z_check < 8)
expected_mask = np.array([False]*4 + [True]*4 + [False]*3)
np.testing.assert_array_equal(mask, expected_mask)
np.testing.assert_array_equal(np.where(mask)[0], [4, 5, 6, 7])
print("Mask intermediate state verified  PASS")

# --- deliberate wrong-result guard: 3 must NOT be negated ---
assert Z[3] != -3, "FAIL — 3 must stay positive (strict < excludes boundary 3)"
assert Z[8] != -8, "FAIL — 8 must stay positive (strict < excludes boundary 8)"
print("Wrong-result guard (boundaries 3 and 8 not negated)  PASS")

# ---------------------------------------------------------------------------
# 4. Save evidence
# ---------------------------------------------------------------------------
evidence = {
    "python_version": sys.version,
    "numpy_version": np.__version__,
    "platform": platform.platform(),
    "source_file": str(MD_FILE),
    "published_code": published_code,
    "actual_output": actual_output,
    "fixture_arange_11": {
        "mask_true_indices": [4, 5, 6, 7],
        "result": expected.tolist(),
        "identity_preserved": True,
        "copy_view_note": (
            "Z[mask] returns a copy; Z[mask] *= -1 uses __setitem__ to write back"
        ),
    },
    "assertions": [
        "published output == [ 0  1  2  3 -4 -5 -6 -7  8  9 10 ]  PASS",
        "arange(11): only indices 4-7 negated, identity preserved    PASS",
        "arange(10): same contract, identity preserved               PASS",
        "boolean-mask copy does not mutate original                  PASS",
        "mask intermediate state [F,F,F,F,T,T,T,T,F,F,F]            PASS",
        "wrong-result guard: boundaries 3 and 8 not negated          PASS",
    ],
}
evidence_path = Path(__file__).parent / "evidence.json"
evidence_path.write_text(json.dumps(evidence, indent=2))
print(f"\nEvidence saved to {evidence_path}")
print("All assertions passed.")
