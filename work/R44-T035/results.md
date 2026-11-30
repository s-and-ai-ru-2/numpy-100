# Exercise 45 verification (R44-T035)

## Environment
- Python: 3.14.7 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Published Example Execution
Extracted directly from `100_Numpy_exercises_with_solutions.md` and `100_Numpy_exercises_with_hints_with_solutions.md`:
```python
import numpy as np

# Reproducible random generation: isolate RNG state to avoid side effects
state = np.random.get_state()
try:
    np.random.seed(42)
    Z = np.random.random(10)
    Z[Z.argmax()] = 0
    print(Z)
finally:
    np.random.set_state(state)

# Documented source policy on ties: Z.argmax() returns the index of the
# *first* maximum occurrence. For [2, 7, 3, 7], only the first 7 (index 1)
# is replaced by 0, resulting in [2, 0, 3, 7].
Z_tie = np.array([2, 7, 3, 7])
Z_tie[Z_tie.argmax()] = 0
print(Z_tie)
```

Output:
```text
[0.37454012 0.         0.73199394 0.59865848 0.15601864 0.15599452
 0.05808361 0.86617615 0.60111501 0.70807258]
[2 0 3 7]
```

## Assertion Results
- Process-global RNG state isolation: verified restored after execution -> PASS
- Deterministic reproduction: fixed seed generates reproducible vector -> PASS
- Documented source policy on tie `[2, 7, 3, 7]`:
  `argmax()` returns index `1`, replacing ONLY the first maximum -> `[2, 0, 3, 7]` -> PASS
- Contrast with all-maxima replacement policy: confirmed to yield `[2, 0, 3, 0]` -> PASS
- Deliberate wrong result guard fired as expected -> PASS

All checks passed successfully.
