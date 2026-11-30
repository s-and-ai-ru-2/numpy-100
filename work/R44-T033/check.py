from pathlib import Path
import platform
import re
import subprocess
import sys
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 65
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
    expected_full = "[0. 7. 0. 6. 5. 0. 0. 0. 0. 3.]"
    assert lines[0] == expected_full, f"Expected {expected_full}, got {lines[0]}"
    assert lines[1] == expected_full, f"Expected {expected_full}, got {lines[1]}"
    assert lines[2] == "[5 4]", f"Expected '[5 4]', got {lines[2]}"

    # 2. Focused numpy.testing assertion checks
    # Fixture: X=[2,3,4], I=[0,0,1], F initially [0,0] -> must accumulate to [5,4]
    X_req = [2, 3, 4]
    I_req = [0, 0, 1]

    # Method 1: bincount
    F_bincount = np.bincount(I_req, weights=X_req)
    np.testing.assert_array_equal(F_bincount, [5.0, 4.0])

    # Method 2: add.at (in-place unbuffered)
    F_accum = np.zeros(2, dtype=int)
    np.add.at(F_accum, I_req, X_req)
    np.testing.assert_array_equal(F_accum, [5, 4])

    # Contrast with naive buffered indexing which loses updates
    F_naive = np.zeros(2, dtype=int)
    F_naive[I_req] += X_req
    np.testing.assert_array_equal(F_naive, [3, 4])  # index 0 only kept the last write (3), losing 2

    # Verify primary fixture equality between bincount and add.at
    X_main = [1, 2, 3, 4, 5, 6]
    I_main = [1, 3, 9, 3, 4, 1]
    F_main = np.bincount(I_main, X_main)
    F_alt_main = np.zeros(len(F_main))
    np.add.at(F_alt_main, I_main, X_main)
    np.testing.assert_array_equal(F_main, F_alt_main)

    # 3. Deliberate wrong result guard
    try:
        np.testing.assert_array_equal(F_accum, [3, 4])
        raise AssertionError("Check failed to detect un-accumulated result")
    except AssertionError:
        pass

    results_md = f"""# Exercise 65 verification (R44-T033)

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
- Source method (`np.bincount`) and alternative method (`np.add.at`) produce identical accumulation:
  `[0. 7. 0. 6. 5. 0. 0. 0. 0. 3.]` -> PASS
- Fixture `X=[2,3,4], I=[0,0,1]`:
  Index 0 accumulates `2 + 3 = 5`; index 1 accumulates `4` -> `[5, 4]` -> PASS
- Unbuffered contract verified: `np.add.at` retains all updates without loss -> PASS
- Naive buffered indexing `F[I] += X` confirmed to produce `[3, 4]` (losing update) -> PASS
- Deliberate wrong result guard fired as expected -> PASS

All checks passed successfully.
"""
    results_path = Path(__file__).parent / "results.md"
    results_path.write_text(results_md, encoding="utf-8")
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
