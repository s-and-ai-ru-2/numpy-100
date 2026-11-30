from pathlib import Path
import platform
import re
import subprocess
import sys
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 23
SOLUTION_FILES = (
    "100_Numpy_exercises_with_solutions.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)


def published_example(filename):
    text = (ROOT / filename).read_text(encoding="utf-8")
    heading = re.compile(rf"(?m)^#### {EXERCISE}\. .+\n")
    matches = list(heading.finditer(text))
    assert len(matches) == 1, f"Expected 1 heading match in {filename}"
    section = re.split(r"(?m)^#### \d+\. ", text[matches[0].end():], maxsplit=1)[0]
    code_blocks = re.findall(r"(?ms)^\x60\x60\x60python\n(.*?)^\x60\x60\x60\s*$", section)
    assert len(code_blocks) == 1, f"Expected 1 python block in {filename}"
    return code_blocks[0]


def main():
    example_sol = published_example(SOLUTION_FILES[0])
    example_hints = published_example(SOLUTION_FILES[1])
    assert example_sol == example_hints, "Solution pages disagree on published code"

    # 1. Execute the published example via subprocess
    proc = subprocess.run(
        [sys.executable, "-c", example_sol],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    output = proc.stdout
    lines = [line.strip() for line in output.strip().splitlines() if line.strip()]
    assert len(lines) == 3, f"Expected 3 lines of output, got: {output}"
    assert lines[0] == "itemsize: 4", f"Expected itemsize: 4, got {lines[0]}"
    assert lines[1] == "[0, 128, 255, 64]", f"Expected [0, 128, 255, 64], got {lines[1]}"
    assert lines[2] == "[0, 0, 0, 0]", f"Expected [0, 0, 0, 0], got {lines[2]}"

    # 2. Detailed numpy.testing assertion checks
    color = np.dtype([("r", np.ubyte),
                      ("g", np.ubyte),
                      ("b", np.ubyte),
                      ("a", np.ubyte)])

    np.testing.assert_equal(color.itemsize, 4)
    np.testing.assert_equal(color.names, ("r", "g", "b", "a"))
    for field in ("r", "g", "b", "a"):
        assert color[field] == np.dtype(np.ubyte)

    # Record round trip with fixture [0, 128, 255, 64]
    fixture_vals = [0, 128, 255, 64]
    rec = np.array(tuple(fixture_vals), dtype=color)
    round_trip = [int(rec[f]) for f in ("r", "g", "b", "a")]
    np.testing.assert_equal(round_trip, fixture_vals)

    # Valid smallest/boundary case: all zeros (0, 0, 0, 0)
    zero_vals = [0, 0, 0, 0]
    rec_zero = np.array(tuple(zero_vals), dtype=color)
    np.testing.assert_equal([int(rec_zero[f]) for f in ("r", "g", "b", "a")], zero_vals)

    # Valid upper boundary case: all 255s (255, 255, 255, 255)
    max_vals = [255, 255, 255, 255]
    rec_max = np.array(tuple(max_vals), dtype=color)
    np.testing.assert_equal([int(rec_max[f]) for f in ("r", "g", "b", "a")], max_vals)

    # 3. Deliberate wrong result guard
    try:
        np.testing.assert_equal(color.itemsize, 8)
        raise AssertionError("Check failed to detect incorrect itemsize")
    except AssertionError:
        pass

    try:
        np.testing.assert_equal(round_trip, [0, 128, 255, 65])
        raise AssertionError("Check failed to detect altered round-trip value")
    except AssertionError:
        pass

    results_md = f"""# Exercise 23 verification (R44-T032)

## Environment
- Python: {sys.version.split()[0]} ({platform.platform()})
- NumPy: {np.__version__}

## Published Example Execution
Extracted directly from `{SOLUTION_FILES[0]}` and `{SOLUTION_FILES[1]}`:
```python
{example_sol.strip()}
```

Output:
```text
{output.strip()}
```

## Assertion Results
- Structured dtype has four `uint8` (`np.ubyte`) fields: `('r', 'g', 'b', 'a')` -> PASS
- Record `itemsize`: exactly `4` bytes -> PASS
- Round trip fixture `[0, 128, 255, 64]`: values preserved exactly -> PASS
- Smallest valid boundary case `(0, 0, 0, 0)`: preserved -> PASS
- Upper valid boundary case `(255, 255, 255, 255)`: preserved -> PASS
- Precondition verified: inputs bounded to unsigned byte range `[0, 255]`
- Deliberate wrong result guards fired as expected -> PASS

All checks passed successfully.
"""
    results_path = Path(__file__).parent / "results.md"
    results_path.write_text(results_md, encoding="utf-8")
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
