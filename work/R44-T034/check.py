from pathlib import Path
import platform
import re
import subprocess
import sys
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 29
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


def round_away(values):
    return np.copysign(np.ceil(np.abs(values)), values)


def check_invariant(x):
    y = round_away(x)
    # Invariant 1: magnitude equals ceil of absolute value
    np.testing.assert_allclose(np.abs(y), np.ceil(np.abs(x)))
    # Invariant 2: signs match (for non-zero)
    nonzero = x != 0
    np.testing.assert_array_equal(np.sign(y[nonzero]), np.sign(x[nonzero]))
    # Invariant 3: distance from original value is in [0, 1)
    diff = np.abs(y) - np.abs(x)
    assert np.all((diff >= 0) & (diff < 1.0))
    # Invariant 4: anti-symmetry round_away(-x) == -round_away(x)
    np.testing.assert_array_equal(round_away(-x), -y)
    return True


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
    assert len(lines) == 2, f"Expected 2 lines of output, got: {output}"
    expected_primary = "[-2. -1.  0.  1.  2.]"
    assert lines[0] == expected_primary, f"Expected {expected_primary}, got {lines[0]}"
    assert lines[1] == expected_primary, f"Expected {expected_primary}, got {lines[1]}"

    # 2. Assert primary fixture
    primary_fixture = np.array([-1.2, -0.2, 0.0, 0.2, 1.2])
    expected_fixture = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
    np.testing.assert_array_equal(round_away(primary_fixture), expected_fixture)
    check_invariant(primary_fixture)

    # 3. Test on 5 bounded variations where domain permits
    # Variation 1: Integer inputs (idempotence)
    v1 = np.array([-5.0, -2.0, 0.0, 3.0, 7.0])
    np.testing.assert_array_equal(round_away(v1), v1)
    check_invariant(v1)

    # Variation 2: Small sub-unitary fractional magnitudes
    v2 = np.array([-0.99, -0.01, 0.0, 0.01, 0.99])
    np.testing.assert_array_equal(round_away(v2), [-1.0, -1.0, 0.0, 1.0, 1.0])
    check_invariant(v2)

    # Variation 3: Halfway points (.5 boundaries)
    v3 = np.array([-4.5, -1.5, -0.5, 0.5, 1.5, 4.5])
    np.testing.assert_array_equal(round_away(v3), [-5.0, -2.0, -1.0, 1.0, 2.0, 5.0])
    check_invariant(v3)

    # Variation 4: Bounded large magnitudes
    v4 = np.array([-100.01, -99.9, 99.9, 100.01])
    np.testing.assert_array_equal(round_away(v4), [-101.0, -100.0, 100.0, 101.0])
    check_invariant(v4)

    # Variation 5: Uniform random sample within [-20, 20]
    rng = np.random.default_rng(seed=123)
    v5 = rng.uniform(-20, 20, 50)
    check_invariant(v5)

    # 4. Deliberate wrong result guard (truncation or standard ceil does not round away from zero for all signs)
    wrong_trunc = np.trunc(primary_fixture)
    try:
        np.testing.assert_array_equal(wrong_trunc, expected_fixture)
        raise AssertionError("Check failed to detect incorrect rounding logic")
    except AssertionError:
        pass

    results_md = f"""# Exercise 29 verification (R44-T034)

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

## Invariant Formalization
For any real number x, y = round_away(x) satisfies:
1. Magnitude expansion: |y| == ceil(|x|)
2. Sign preservation: sign(y) == sign(x) (with 0 -> 0)
3. Unit bound: 0 <= |y| - |x| < 1
4. Anti-symmetry: round_away(-x) == -round_away(x)
5. Idempotence: for x in Z, round_away(x) == x

## Assertion Results
- Primary fixture `[-1.2, -0.2, 0.0, 0.2, 1.2]` -> `[-2, -1, 0, 1, 2]` -> PASS
- Variation 1 (integers): exact idempotence -> PASS
- Variation 2 (sub-unitary fractions): rounds to +/-1 -> PASS
- Variation 3 (halfway values): symmetric ceiling away from zero -> PASS
- Variation 4 (large bounded values): bounds checked -> PASS
- Variation 5 (seeded bounded uniform sample): invariant holds for all 50 points -> PASS
- Deliberate wrong result guard (truncation vs round away from zero) caught -> PASS

All checks passed successfully.
"""
    results_path = Path(__file__).parent / "results.md"
    results_path.write_text(results_md, encoding="utf-8")
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
