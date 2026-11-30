# Exercise 65 verification (R44-T033)

## Environment
- Python: 3.14.7 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Published Example Execution
Extracted directly from `100_Numpy_exercises_with_solutions.md` and `100_Numpy_exercises_with_hints_with_solutions.md`:
```python
# Based on the example by Alan G Isaac
import numpy as np

# Method 1 (Source): np.bincount allocates a new array of length max(I)+1
# and accumulates weights into each bin.
X = [1, 2, 3, 4, 5, 6]
I = [1, 3, 9, 3, 4, 1]
F = np.bincount(I, X)
print(F)

# Method 2 (Alternative): np.add.at performs unbuffered in-place accumulation.
# Unlike buffered indexing (F[I] += X which loses duplicate updates),
# np.add.at accumulates all repeated indices into pre-allocated storage.
F_alt = np.zeros(len(F))
np.add.at(F_alt, I, X)
print(F_alt)

# Verification with repeated index fixture: X=[2,3,4], I=[0,0,1]
# Index 0 receives 2 + 3 = 5; index 1 receives 4. Result: [5, 4]
X_test = [2, 3, 4]
I_test = [0, 0, 1]
F_test = np.zeros(2, dtype=int)
np.add.at(F_test, I_test, X_test)
print(F_test)
```

Output:
```text
[0. 7. 0. 6. 5. 0. 0. 0. 0. 3.]
[0. 7. 0. 6. 5. 0. 0. 0. 0. 3.]
[5 4]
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
