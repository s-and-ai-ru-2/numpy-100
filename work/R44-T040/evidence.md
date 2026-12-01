# Exercise 62 Verification Evidence (R44-T040)

## Tool Versions
- Python: `Python 3.9.6` (`macOS-27.2.1-arm64-arm-64bit`)
- NumPy: `2.0.2`

## Inputs & Intermediate State
- Concrete broadcasting inputs:
  - `A = np.array([[10], [20], [30]])` — shape `(3, 1)`
  - `B = np.array([[1, 2, 3]])` — shape `(1, 3)`
  - `it = np.nditer([A, B, None])` allocates output operand `it.operands[2]` with broadcast shape `(3, 3)`
  - First iteration: `x = 10` (from `A[0, 0]`), `y = 1` (from `B[0, 0]`), `z[...] = x + y` writes `11` into `it.operands[2][0, 0]`
- Equivalent `arange` inputs:
  - `A = np.arange(3).reshape(3, 1)` — shape `(3, 1)`
  - `B = np.arange(3).reshape(1, 3)` — shape `(1, 3)`

## Expected vs Actual Results (Real Example)
Command: `python3 work/R44-T040/check.py` (exit code `0`)

- Concrete `(3, 1)` + `(1, 3)` output:
  - Expected: `[[11, 12, 13], [21, 22, 23], [31, 32, 33]]`
  - Actual:
    ```text
    [[11 12 13]
     [21 22 23]
     [31 32 33]]
    ```
- `arange` `(3, 1)` + `(1, 3)` output:
  - Expected: `[[0, 1, 2], [1, 2, 3], [2, 3, 4]]`
  - Actual:
    ```text
    [[0 1 2]
     [1 2 3]
     [2 3 4]]
    ```
- Verification output:
  ```text
  [[11 12 13]
   [21 22 23]
   [31 32 33]]
  [[0 1 2]
   [1 2 3]
   [2 3 4]]
  R44-T040 check passed: extracted exercise 62 example matches expected results.
  ```

## Temporary Mutant Verification (Reverted, Not Committed)
Mutant applied temporarily in `source/exercises100.ktx` (and regenerated into markdown):
replaced `z[...] = x + y` with `z[...] = x - y`.

Command: `python3 work/R44-T040/check.py` (exit code `1`)

Failure output:
```text
Traceback (most recent call last):
  File "/Users/lorddaksh/S & Ai project (1st year)/numpy-100/work/R44-T040/check.py", line 122, in <module>
    main()
  File "/Users/lorddaksh/S & Ai project (1st year)/numpy-100/work/R44-T040/check.py", line 104, in main
    parsed, stdout = verify_code(example_sol)
  File "/Users/lorddaksh/S & Ai project (1st year)/numpy-100/work/R44-T040/check.py", line 87, in verify_code
    np.testing.assert_array_equal(parsed[0], EXPECTED_CONCRETE)
  File "/Users/lorddaksh/Library/Python/3.9/lib/python/site-packages/numpy/_utils/__init__.py", line 85, in wrapper
    return fun(*args, **kwargs)
  File "/Users/lorddaksh/Library/Python/3.9/lib/python/site-packages/numpy/testing/_private/utils.py", line 1021, in assert_array_equal
    assert_array_compare(operator.__eq__, actual, desired, err_msg=err_msg,
  File "/Library/Developer/CommandLineTools/Library/Frameworks/Python.framework/Versions/3.9/lib/python3.9/contextlib.py", line 79, in inner
    return func(*args, **kwds)
  File "/Users/lorddaksh/Library/Python/3.9/lib/python/site-packages/numpy/testing/_private/utils.py", line 885, in assert_array_compare
    raise AssertionError(msg)
AssertionError: 
Arrays are not equal

Mismatched elements: 9 / 9 (100%)
Max absolute difference among violations: 6
Max relative difference among violations: 0.46153846
 ACTUAL: array([[ 9,  8,  7],
       [19, 18, 17],
       [29, 28, 27]])
 DESIRED: array([[11, 12, 13],
       [21, 22, 23],
       [31, 32, 33]])
```
