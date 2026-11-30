"""Execute and verify the published answer for NumPy exercise 15."""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "source" / "exercises100.ktx"
EVIDENCE = Path(__file__).resolve().parent / "evidence.json"
EXPECTED_STDOUT = (
    "[[1 1 1 1 1]\n"
    " [1 0 0 0 1]\n"
    " [1 0 0 0 1]\n"
    " [1 1 1 1 1]]\n"
    "border ones: 14\n"
    "interior zeros: 6\n"
    "[[1 1 1]]\n"
)
EXPECTED_4X5 = [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1],
]
EXPECTED_1X3 = [[1, 1, 1]]


def block(source_text, key):
    match = re.search(rf"(?ms)^< {re.escape(key)}\s*\n(.*?)(?=^< )", source_text)
    if not match:
        raise AssertionError(f"Could not find authoritative {key} block")
    return match.group(1).rstrip()


def main():
    source_text = SOURCE.read_text(encoding="utf-8")
    question = block(source_text, "q15")
    hint = block(source_text, "h15")
    answer = block(source_text, "a15")
    if question != "Create a 2d array with 1 on the border and 0 inside (★☆☆)":
        raise AssertionError("q15 changed; this task should preserve the challenge")
    if "both dimensions are at least 3" not in hint:
        raise AssertionError("h15 must state when the interior slice exists")

    # Run the authoritative answer block, then assert its arrays and boundary
    # behavior in the same subprocess so the check cannot drift from the article.
    validation = "\n".join(
        [
            "import numpy as np",
            answer,
            "assert Z.dtype == np.uint8",
            f"np.testing.assert_array_equal(Z, {EXPECTED_4X5!r})",
            "assert np.count_nonzero(Z) == 14",
            "assert np.count_nonzero(Z[1:-1, 1:-1] == 0) == 6",
            "assert Z_small.dtype == np.uint8",
            f"np.testing.assert_array_equal(Z_small, {EXPECTED_1X3!r})",
        ]
    )
    result = subprocess.run(
        [sys.executable, "-c", validation],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    evidence = {
        "task": "R44-T042",
        "source": "source/exercises100.ktx#a15",
        "source_sha256": hashlib.sha256(answer.encode("utf-8")).hexdigest(),
        "input": {"main_shape": [4, 5], "boundary_shape": [1, 3]},
        "expected": {
            "main_array": EXPECTED_4X5,
            "border_ones": 14,
            "interior_zeros": 6,
            "boundary_array": EXPECTED_1X3,
            "stdout": EXPECTED_STDOUT,
        },
        "actual": {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        },
        "tools": {"python": sys.version, "numpy": np.__version__},
    }
    EVIDENCE.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    if result.returncode:
        raise subprocess.CalledProcessError(
            result.returncode,
            result.args,
            output=result.stdout,
            stderr=result.stderr,
        )
    if result.stdout != EXPECTED_STDOUT:
        raise AssertionError(
            f"Expected published output {EXPECTED_STDOUT!r}, got {result.stdout!r}"
        )

    for relative in (
        "100_Numpy_exercises_with_solutions.md",
        "100_Numpy_exercises_with_hints_with_solutions.md",
    ):
        rendered = (ROOT / relative).read_text(encoding="utf-8")
        section = rendered.split("#### 15.", 1)[1].split("#### 16.", 1)[0]
        if f"```python\n{answer}\n```" not in section:
            raise AssertionError(f"Rendered exercise 15 is out of sync in {relative}")

    print("Exercise 15 published answer: PASS (4x5 border/interior and 1x3 boundary)")


if __name__ == "__main__":
    main()
