"""
R44-T026 checker — exercise 38: np.fromiter with a generator.

Extracts the actual published solution from the generated markdown
(100_Numpy_exercises_with_solutions.md), executes it via subprocess,
asserts expected results, and fails non-zero on any assertion failure.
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
    r"#### 38\. Consider a generator.*?```python\n(.*?)```",
    re.DOTALL,
)
match = pattern.search(md_text)
assert match, "Exercise 38 code block not found in the generated markdown."
published_code = match.group(1)

# ---------------------------------------------------------------------------
# 2. Execute the published code as-is via subprocess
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

lines = actual_output.splitlines()
assert len(lines) >= 4, f"Expected at least 4 output lines, got {len(lines)}: {lines}"

# 3. Assertions with explicit floating tolerance
np.testing.assert_allclose(
    np.array([float(v) for v in lines[0].strip("[]").split()]),
    np.arange(10, dtype=float),
    rtol=1e-12,
    atol=0.0,
    err_msg=f"Z values mismatch: {lines[0]}",
)

assert lines[1].strip() == "(10,)", f"Shape mismatch: {lines[1]!r}"
assert lines[2].strip() == "[]", f"Exhausted generator should yield [], got: {lines[2]!r}"

int_line = lines[3].strip()
assert int_line.startswith("[0 1 2 3 4 5 6 7 8 9]"), f"Integer array mismatch: {int_line!r}"
assert "int" in int_line, f"Expected int dtype in: {int_line!r}"

# 4. Deliberate wrong-result guard: array must NOT be [1..10]
wrong = np.arange(1, 11, dtype=float)
actual_arr = np.array([float(v) for v in lines[0].strip("[]").split()])
assert not np.allclose(actual_arr, wrong, rtol=1e-12, atol=0.0), (
    "FAIL — array matches the deliberate wrong result [1..10]."
)

# 5. Save evidence
evidence = {
    "python_version": sys.version,
    "numpy_version": np.__version__,
    "platform": platform.platform(),
    "source_file": str(MD_FILE),
    "published_code": published_code,
    "actual_output": actual_output,
    "assertions": [
        "Z == [0. 1. 2. 3. 4. 5. 6. 7. 8. 9.] (allclose, rtol=1e-12)  PASS",
        "Z.shape == (10,)                                              PASS",
        "exhausted generator yields []                                 PASS",
        "integer variant produces [0..9] int64                         PASS",
        "wrong-result guard ([1..10]) not triggered                    PASS",
    ],
}
evidence_path = Path(__file__).parent / "evidence.json"
evidence_path.write_text(json.dumps(evidence, indent=2))
print(f"\nEvidence saved to {evidence_path}")
print("All assertions passed.")
