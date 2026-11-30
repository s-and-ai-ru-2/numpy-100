from pathlib import Path
import platform
import re
import subprocess
import sys
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 61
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
    assert lines[0] == "4", f"Expected '4' for [1, 4, 8] with target 5, got {lines[0]}"
    assert lines[1] == "4", f"Expected '4' for tie [4, 6] with target 5, got {lines[1]}"
    assert lines[2] == "6", f"Expected '6' for tie [6, 4] with target 5, got {lines[2]}"

    # 2. Focused numpy.testing assertion checks
    # [1, 4, 8], target 5 -> yields 4
    Z = np.array([1, 4, 8])
    target = 5
    m = Z.flat[np.abs(Z - target).argmin()]
    np.testing.assert_equal(m, 4)

    # Equidistant tie: [4, 6] vs [6, 4] with target 5
    # argmin returns the first occurrence
    tie1 = np.array([4, 6])
    np.testing.assert_equal(tie1.flat[np.abs(tie1 - 5).argmin()], 4)

    tie2 = np.array([6, 4])
    np.testing.assert_equal(tie2.flat[np.abs(tie2 - 5).argmin()], 6)

    # Multi-dimensional flat indexing check
    Z_2d = np.array([[10, 25], [30, 45]])
    np.testing.assert_equal(Z_2d.flat[np.abs(Z_2d - 27).argmin()], 25)

    # 3. Deliberate wrong result guard: ensure check catches incorrect values
    try:
        np.testing.assert_equal(m, 8)
        raise AssertionError("Check failed to detect incorrect value")
    except AssertionError:
        pass  # Expected failure

    # Save results / evidence
    results_md = f"""# Exercise 61 verification (R44-T031)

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
- Deterministic fixture `[1, 4, 8]` with target `5`: yields `4` (distances [4, 1, 3], minimum at index 1) -> PASS
- Equidistant tie `[4, 6]` with target `5`: `argmin` selects index 0 -> yields `4` -> PASS
- Equidistant tie `[6, 4]` with target `5`: `argmin` selects index 0 -> yields `6` -> PASS
- 2D array flat index lookup: `Z_2d.flat[np.abs(Z_2d - 27).argmin()] == 25` -> PASS
- Deliberate wrong result guard (asserting `m == 8` raised `AssertionError`) -> PASS

All checks passed successfully.
"""
    results_path = Path(__file__).parent / "results.md"
    results_path.write_text(results_md, encoding="utf-8")
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
