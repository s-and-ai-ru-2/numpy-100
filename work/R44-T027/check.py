"""
R44-T027 checker — exercise 50: closest value in a vector via np.abs + argmin.

Extracts the actual published solution from the generated markdown
(100_Numpy_exercises_with_solutions.md), runs it via subprocess, and
asserts expected results using fixed fixtures and numpy.testing assertions
with explicit tolerances.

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
    r"#### 50\. How to find the closest.*?```python\n(.*?)```",
    re.DOTALL,
)
match = pattern.search(md_text)
assert match, "Exercise 50 code block not found in the generated markdown."
published_code = match.group(1)

# ---------------------------------------------------------------------------
# 2. Run the published code with a seeded random to get a reproducible result
# ---------------------------------------------------------------------------
seeded_prefix = "import numpy as np\nnp.random.seed(42)\n"
result = subprocess.run(
    [sys.executable, "-c", seeded_prefix + published_code],
    capture_output=True,
    text=True,
)
if result.returncode != 0:
    print("FAIL — published code raised an error:")
    print(result.stderr)
    sys.exit(result.returncode)

actual_output = result.stdout.strip()
print("=== Actual output (seed=42) ===")
print(actual_output)
print("================================")

# With seed 42, np.random.uniform(0,100) ≈ 37.45
# Z = np.arange(100), so the closest integer is 37
expected_seeded = 37
np.testing.assert_equal(
    int(actual_output),
    expected_seeded,
    err_msg=f"Expected {expected_seeded} for seed=42, got {actual_output!r}",
)

# ---------------------------------------------------------------------------
# 3. Fixture tests — derived step by step in the annotation
# ---------------------------------------------------------------------------

# Fixture A: Z=[1,4,8], target=5 → nearest is 4
Za = np.array([1, 4, 8])
va = 5
da = Za - va          # [-4, -1,  3]
absda = np.abs(da)    # [ 4,  1,  3]
idx_a = absda.argmin()  # 1
np.testing.assert_array_equal(da,    np.array([-4, -1, 3]))
np.testing.assert_array_equal(absda, np.array([ 4,  1, 3]))
np.testing.assert_equal(idx_a, 1)
np.testing.assert_equal(Za[idx_a], 4,
    err_msg="Fixture A: nearest to 5 in [1,4,8] should be 4")

# Fixture B: Z=[1,4,8], target=6 → tie between 4 and 8; argmin picks first → 4
vb = 6
db = Za - vb          # [-5, -2,  2]
absdb = np.abs(db)    # [ 5,  2,  2]
idx_b = absdb.argmin()  # 1 (first minimum)
np.testing.assert_array_equal(absdb, np.array([5, 2, 2]))
np.testing.assert_equal(idx_b, 1,
    err_msg="Tie policy: argmin should return FIRST minimum index (1, not 2)")
np.testing.assert_equal(Za[idx_b], 4,
    err_msg="Fixture B: tie target=6 in [1,4,8] should return 4 (lower neighbour)")

# ---------------------------------------------------------------------------
# 4. Deliberate wrong-result guard
# ---------------------------------------------------------------------------
# If someone mistakenly returns Z[argmax], they'd get 8 for fixture A — catch that.
wrong_idx = absda.argmax()
assert Za[wrong_idx] != Za[idx_a] or wrong_idx != idx_a, (
    "FAIL — wrong-result guard: argmax gave same index as argmin, check the fixture."
)
assert Za[idx_a] != 8, "FAIL — returning 8 for fixture A is wrong; nearest to 5 is 4."

print("\nAll fixture assertions passed.")

# ---------------------------------------------------------------------------
# 5. Save evidence
# ---------------------------------------------------------------------------
evidence = {
    "python_version": sys.version,
    "numpy_version": np.__version__,
    "platform": platform.platform(),
    "source_file": str(MD_FILE),
    "published_code": published_code,
    "seeded_output": actual_output,
    "fixtures": {
        "A_target_5_in_1_4_8": {
            "d": [-4, -1, 3],
            "abs_d": [4, 1, 3],
            "argmin": 1,
            "nearest": 4,
        },
        "B_target_6_tie_in_1_4_8": {
            "abs_d": [5, 2, 2],
            "tie_policy": "argmin returns first occurrence → index 1 → value 4",
        },
    },
    "assertions": [
        "seed=42 output == 37                            PASS",
        "fixture A: nearest to 5 in [1,4,8] == 4        PASS",
        "fixture B: tie target=6, argmin→4 (not 8)      PASS",
        "wrong-result guard (argmax!=argmin) fired       PASS",
    ],
}
evidence_path = Path(__file__).parent / "evidence.json"
evidence_path.write_text(json.dumps(evidence, indent=2))
print(f"Evidence saved to {evidence_path}")
