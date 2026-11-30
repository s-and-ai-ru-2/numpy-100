"""Execute and verify the published comparison for NumPy exercise 41."""

import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "source" / "exercises100.ktx"
EVIDENCE = Path(__file__).resolve().parent / "evidence.json"
EXPECTED_LINES = [
    "arange 0..9: 45",
    "integer [1, 2, 3]: 6 6",
    "float [0.25, -1.5, 2.0, 0.125]: 0.875 0.875",
]
TIMING_PATTERN = re.compile(
    r"local best of 3, 4 float values \(ns/call\): "
    r"add\.reduce=([0-9]+); np\.sum=([0-9]+)"
)


def block(source_text, key):
    match = re.search(rf"(?ms)^< {re.escape(key)}\s*\n(.*?)(?=^< )", source_text)
    if not match:
        raise AssertionError(f"Could not find authoritative {key} block")
    return match.group(1).rstrip()


def main():
    source_text = SOURCE.read_text(encoding="utf-8")
    question = block(source_text, "q41")
    hint = block(source_text, "h41")
    answer = block(source_text, "a41")
    if question != "How to sum a small array faster than np.sum? (★★☆)":
        raise AssertionError("q41 changed; this task should preserve the challenge")
    if "np.add.reduce(values)" not in hint or "np.sum(values)" not in hint:
        raise AssertionError("h41 must point to both comparison methods")

    # Execute the article's answer block itself, then verify its fixture values
    # and outputs in the same subprocess so the check cannot drift from source.
    validation = "\n".join(
        [
            "import numpy as np",
            answer,
            "np.testing.assert_array_equal(Z, np.arange(10))",
            "np.testing.assert_array_equal(int_values, [1, 2, 3])",
            "assert int_reduce == int_sum == 6",
            "np.testing.assert_array_equal(float_values, [0.25, -1.5, 2.0, 0.125])",
            "np.testing.assert_allclose(float_reduce, 0.875, rtol=0, atol=1e-12)",
            "np.testing.assert_allclose(float_sum, 0.875, rtol=0, atol=1e-12)",
            "np.testing.assert_allclose(float_reduce, float_sum, rtol=0, atol=1e-12)",
            "assert reduce_ns > 0 and sum_ns > 0",
            "assert math.isfinite(reduce_ns) and math.isfinite(sum_ns)",
        ]
    )
    validation = "import math\n" + validation
    result = subprocess.run(
        [sys.executable, "-c", validation],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    lines = result.stdout.splitlines()
    timing_match = TIMING_PATTERN.fullmatch(lines[3]) if len(lines) == 4 else None
    actual_timing = (
        {
            "add_reduce_ns_per_call": int(timing_match.group(1)),
            "np_sum_ns_per_call": int(timing_match.group(2)),
            "interpretation": "local measurement only; not a universal speed claim",
        }
        if timing_match
        else None
    )
    evidence = {
        "task": "R44-T043",
        "source": "source/exercises100.ktx#a41",
        "source_sha256": hashlib.sha256(answer.encode("utf-8")).hexdigest(),
        "input": {
            "integer_values": [1, 2, 3],
            "float_values": [0.25, -1.5, 2.0, 0.125],
            "timed_array": "the same fixed float_values array",
            "timing_repeats": 3,
            "calls_per_repeat": 10000,
        },
        "expected": {
            "integer_sum": 6,
            "float_sum": 0.875,
            "fixed_stdout_lines": EXPECTED_LINES,
            "rtol": 0,
            "atol": 1e-12,
        },
        "actual": {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
            "timing": actual_timing,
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
    if lines[:3] != EXPECTED_LINES:
        raise AssertionError(f"Unexpected comparison output: {lines[:3]!r}")
    if timing_match is None:
        raise AssertionError(f"Missing local timing measurements: {lines!r}")
    if not all(math.isfinite(value) and value > 0 for value in actual_timing.values() if isinstance(value, (int, float))):
        raise AssertionError("Timing measurements must be finite positive values")

    for relative in (
        "100_Numpy_exercises_with_solutions.md",
        "100_Numpy_exercises_with_hints_with_solutions.md",
    ):
        rendered = (ROOT / relative).read_text(encoding="utf-8")
        section = rendered.split("#### 41.", 1)[1].split("#### 42.", 1)[0]
        if f"```python\n{answer}\n```" not in section:
            raise AssertionError(f"Rendered exercise 41 is out of sync in {relative}")

    print("Exercise 41 published comparison: PASS (integer and float fixtures; local timings recorded)")


if __name__ == "__main__":
    main()
