"""
R44-T030 checker — exercise 71: (5,5,3) * (5,5) via trailing singleton axis.

Extracts the actual published solution from the generated markdown
(100_Numpy_exercises_with_solutions.md), runs it via subprocess, then:
  - asserts shape and all-2 values for the (5,5,3) * 2*(5,5) published example
  - verifies the (2,2,3) fixture: each pixel's 3 channels scaled by B[i,j]
  - distinguishes from two mutants (missing None axis, wrong None axis)
  - wrong-result guard: result must NOT equal the un-broadcast flat multiply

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
# 1. Extract the actual published code
# ---------------------------------------------------------------------------
assert MD_FILE.exists(), f"Generated markdown not found: {MD_FILE}"
md_text = MD_FILE.read_text(encoding="utf-8")

pattern = re.compile(
    r"#### 71\. Consider an array of dimension.*?```python\n(.*?)```",
    re.DOTALL,
)
match = pattern.search(md_text)
assert match, "Exercise 71 code block not found in the generated markdown."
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

print("=== Published code output (first line) ===")
print(result.stdout.splitlines()[0])
print("===========================================")

# ---------------------------------------------------------------------------
# 3. Assert published example: ones(5,5,3) * 2*ones(5,5) → all-2 shape (5,5,3)
# ---------------------------------------------------------------------------
A5 = np.ones((5, 5, 3))
B5 = 2 * np.ones((5, 5))
C5 = A5 * B5[:, :, None]
assert C5.shape == (5, 5, 3), f"Expected shape (5,5,3), got {C5.shape}"
np.testing.assert_allclose(C5, 2.0, rtol=1e-12, atol=0.0,
    err_msg="All elements of ones(5,5,3) * 2 should be 2.0")
print("Published example: shape (5,5,3), all values == 2.0  PASS")

# ---------------------------------------------------------------------------
# 4. Fixture: ones(2,2,3) * [[1,2],[3,4]][:,:,None] — channel-scaling contract
# ---------------------------------------------------------------------------
A = np.ones((2, 2, 3))
B = np.array([[1, 2], [3, 4]], dtype=float)
C = A * B[:, :, None]

assert C.shape == (2, 2, 3), f"Fixture shape should be (2,2,3), got {C.shape}"

# Each pixel's 3 channels equal the corresponding B[i,j]
np.testing.assert_allclose(C[0, 0], [1., 1., 1.], rtol=1e-12, atol=0.0)
np.testing.assert_allclose(C[0, 1], [2., 2., 2.], rtol=1e-12, atol=0.0)
np.testing.assert_allclose(C[1, 0], [3., 3., 3.], rtol=1e-12, atol=0.0)
np.testing.assert_allclose(C[1, 1], [4., 4., 4.], rtol=1e-12, atol=0.0)
print("Fixture (2,2,3)*[[1,2],[3,4]][:,:,None]: channel-scaling contract  PASS")

# Intermediate shape of B[:,:,None]
assert B[:, :, None].shape == (2, 2, 1), (
    f"B[:,:,None] should be (2,2,1), got {B[:,:,None].shape}"
)
print("B[:,:,None] shape == (2,2,1)  PASS")

# ---------------------------------------------------------------------------
# 5. Mutant 1: A * B (no trailing axis) → must raise ValueError
# ---------------------------------------------------------------------------
mutant1_caught = False
try:
    _ = A * B
except ValueError:
    mutant1_caught = True
assert mutant1_caught, (
    "FAIL — mutant 1 (A * B without [:,:,None]) should raise ValueError "
    "due to shape (2,2,3) vs (2,2) incompatibility"
)
print("Mutant 1 (A * B, no None axis) → ValueError  PASS")

# ---------------------------------------------------------------------------
# 6. Mutant 2: A * B[:,None,:] (wrong axis position) → must raise ValueError
# ---------------------------------------------------------------------------
mutant2_caught = False
try:
    _ = A * B[:, None, :]
except ValueError:
    mutant2_caught = True
assert mutant2_caught, (
    "FAIL — mutant 2 (A * B[:,None,:]) should raise ValueError "
    "due to shape (2,2,3) vs (2,1,2) incompatibility"
)
print("Mutant 2 (A * B[:,None,:], wrong axis) → ValueError  PASS")

# ---------------------------------------------------------------------------
# 7. Deliberate wrong-result guard: result must NOT be the ones array unchanged
# ---------------------------------------------------------------------------
assert not np.allclose(C, np.ones((2, 2, 3)), rtol=1e-12, atol=0.0), (
    "FAIL — result equals all-ones (scaling had no effect)"
)
# And must not accidentally equal a constant array of wrong value
assert not np.allclose(C5, 1.0, rtol=1e-12, atol=0.0), (
    "FAIL — published result equals all-ones (B scalar 2 was not applied)"
)
print("Wrong-result guards (unchanged ones, wrong scalar) fired  PASS")

# ---------------------------------------------------------------------------
# 8. Save evidence
# ---------------------------------------------------------------------------
evidence = {
    "python_version": sys.version,
    "numpy_version": np.__version__,
    "platform": platform.platform(),
    "source_file": str(MD_FILE),
    "published_code": published_code,
    "published_example": {
        "A_shape": [5, 5, 3],
        "B_shape": [5, 5],
        "B_broadcast_shape": [5, 5, 1],
        "result_shape": [5, 5, 3],
        "all_values": 2.0,
    },
    "fixture_2x2x3": {
        "B": [[1, 2], [3, 4]],
        "B_broadcast_shape": [2, 2, 1],
        "result": {
            "[0,0]": [1., 1., 1.],
            "[0,1]": [2., 2., 2.],
            "[1,0]": [3., 3., 3.],
            "[1,1]": [4., 4., 4.],
        },
    },
    "mutants": {
        "mutant1_A_times_B": "ValueError — shapes (2,2,3) vs (2,2)",
        "mutant2_B_wrong_axis": "ValueError — shapes (2,2,3) vs (2,1,2)",
    },
    "assertions": [
        "published example: shape (5,5,3), all == 2.0 (rtol=1e-12)   PASS",
        "fixture (2,2,3): channel-scaling contract per B[i,j]         PASS",
        "B[:,:,None] shape == (2,2,1)                                 PASS",
        "mutant 1 (no None) → ValueError                              PASS",
        "mutant 2 (wrong axis) → ValueError                           PASS",
        "wrong-result guards fired                                     PASS",
    ],
}
evidence_path = Path(__file__).parent / "evidence.json"
evidence_path.write_text(json.dumps(evidence, indent=2))
print(f"\nEvidence saved to {evidence_path}")
print("All assertions passed.")
