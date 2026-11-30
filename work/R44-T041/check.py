"""Run and verify the published answer for NumPy exercise 66."""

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
EXPECTED_STDOUT = "2\n2\n"
INPUT_DESCRIPTION = {
    "shape": [1, 3, 3],
    "dtype": "uint8",
    "rgb_pixels": [[255, 0, 0], [0, 0, 255], [255, 0, 0]],
    "expected_unique_colors": [[0, 0, 255], [255, 0, 0]],
    "expected_packed_values": [[255, 16711680, 255]],
}


def main():
    source_text = SOURCE.read_text(encoding="utf-8")
    match = re.search(r"(?ms)^< a66\s*\n(.*?)(?=^< )", source_text)
    if not match:
        raise AssertionError("Could not find the authoritative a66 answer block")
    answer = match.group(1).rstrip()

    # Execute the authoritative answer block itself, then check its intermediate
    # RGB array and packed channel values in the same Python process.
    validation = "\n".join(
        [
            "import numpy as np",
            answer,
            "assert I.dtype == np.uint8",
            "np.testing.assert_array_equal(I[0], [[255, 0, 0], [0, 0, 255], [255, 0, 0]])",
            "np.testing.assert_array_equal(colors, [[0, 0, 255], [255, 0, 0]])",
            "np.testing.assert_array_equal(I24, [[255, 16711680, 255]])",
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
        "task": "R44-T041",
        "source": "source/exercises100.ktx#a66",
        "source_sha256": hashlib.sha256(answer.encode("utf-8")).hexdigest(),
        "input": INPUT_DESCRIPTION,
        "expected": {"stdout": EXPECTED_STDOUT, "unique_color_count": 2},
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
            "Expected the example to print the unique-color count twice as "
            f"{EXPECTED_STDOUT!r}, got {result.stdout!r}"
        )

    for relative in (
        "100_Numpy_exercises_with_solutions.md",
        "100_Numpy_exercises_with_hints_with_solutions.md",
    ):
        rendered = (ROOT / relative).read_text(encoding="utf-8")
        if answer not in rendered:
            raise AssertionError(f"Generated answer block is missing from {relative}")

    print("Exercise 66 published answer: PASS (unique RGB colors = 2; dtype = uint8)")


if __name__ == "__main__":
    main()
