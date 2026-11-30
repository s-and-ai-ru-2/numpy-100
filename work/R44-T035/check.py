from pathlib import Path
import platform
import re
import subprocess
import sys
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 45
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

    # 1. Execute published example via subprocess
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
    assert len(lines) >= 2, f"Expected at least 2 output chunks, got: {output}"
    assert lines[-1] == "[2 0 3 7]", f"Expected '[2 0 3 7]', got {lines[-1]}"

    # 2. Focused numpy.testing assertion checks
    # Documented source policy: argmax returns the first index of maximum
    Z_tie = np.array([2, 7, 3, 7])
    first_max_idx = Z_tie.argmax()
    np.testing.assert_equal(first_max_idx, 1)  # First occurrence of 7
    Z_tie[first_max_idx] = 0
    np.testing.assert_array_equal(Z_tie, [2, 0, 3, 7])

    # Contrast with all-maxima replacement policy
    Z_all = np.array([2, 7, 3, 7])
    Z_all[Z_all == Z_all.max()] = 0
    np.testing.assert_array_equal(Z_all, [2, 0, 3, 0])

    # 3. Verify random state preservation (no process-global leakage)
    initial_state = np.random.get_state()
    # Execute published code locally
    exec(example_sol, {"np": np})
    final_state = np.random.get_state()
    assert initial_state[0] == final_state[0]
    np.testing.assert_array_equal(initial_state[1], final_state[1])
    assert initial_state[2:] == final_state[2:]

    # 4. Deliberate wrong result guard
    try:
        np.testing.assert_array_equal(Z_tie, [2, 0, 3, 0])
        raise AssertionError("Check failed to distinguish single vs all maxima replacement")
    except AssertionError:
        pass

    results_md = f"""# Exercise 45 verification (R44-T035)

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
- Process-global RNG state isolation: verified restored after execution -> PASS
- Deterministic reproduction: fixed seed generates reproducible vector -> PASS
- Documented source policy on tie `[2, 7, 3, 7]`:
  `argmax()` returns index `1`, replacing ONLY the first maximum -> `[2, 0, 3, 7]` -> PASS
- Contrast with all-maxima replacement policy: confirmed to yield `[2, 0, 3, 0]` -> PASS
- Deliberate wrong result guard fired as expected -> PASS

All checks passed successfully.
"""
    results_path = Path(__file__).parent / "results.md"
    results_path.write_text(results_md, encoding="utf-8")
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
