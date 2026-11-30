# Exercise 29 verification (R44-T034)

## Environment
- Python: 3.14.7 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Published Example Execution
Extracted directly from `100_Numpy_exercises_with_solutions.md` and `100_Numpy_exercises_with_hints_with_solutions.md`:
```python
# Based on the example by Charles R Harris
import numpy as np


def round_away(values):
    # Invariant: |round_away(x)| == ceil(|x|) and sign(round_away(x)) == sign(x)
    return np.copysign(np.ceil(np.abs(values)), values)


# Primary fixture: [-1.2, -0.2, 0, 0.2, 1.2] rounds away from zero to [-2, -1, 0, 1, 2]
Z = np.array([-1.2, -0.2, 0.0, 0.2, 1.2])
print(round_away(Z))

# Alternative readable method yields identical values
print(np.where(Z > 0, np.ceil(Z), np.floor(Z)))
```

Output:
```text
[-2. -1.  0.  1.  2.]
[-2. -1.  0.  1.  2.]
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
