# Exercise 97 Verification Evidence (R44-T039)

## Tool Versions
- Python: `Python 3.9.6` (`macOS-27.2.1-arm64-arm-64bit`)
- NumPy: `2.0.2`

## Inputs
- Fixed verification vectors (substituted for `np.random.uniform(0, 1, 10)` and used in the concrete experiment):
  - `A = np.array([1, 2])` (`n = 2`)
  - `B = np.array([3, 4])` (`m = 2`)

## Expected vs Actual Results (Real Example)
Command: `python3 work/R44-T039/check.py` (exit code `0`)

| Operation | Expression | Expected (`A=[1,2], B=[3,4]`) | Actual Output / Type / Shape / Memory | Counterpart Check | Status |
|---|---|---|---|---|---|
| Sum | `np.einsum('i->', A)` | `3` | `3`, `int64`, shape `()`, `shares_memory: False` | `== np.sum(A)` (`3`) | PASS |
| Elementwise product | `np.einsum('i,i->i', A, B)` | `[3, 8]` | `[3, 8]`, `ndarray`, shape `(2,)`, `.base is None: True`, `shares_memory: False` | `== A * B` (`[3, 8]`) | PASS |
| Inner product | `np.einsum('i,i', A, B)` | `11` | `11`, `int64`, shape `()`, `shares_memory: False` | `== np.inner(A, B)` (`11`) | PASS |
| Outer product | `np.einsum('i,j->ij', A, B)` | `[[3, 4], [6, 8]]` | `[[3, 4], [6, 8]]`, `ndarray`, shape `(2, 2)`, `.base is None: True`, `shares_memory: False` | `== np.outer(A, B)` (`[[3, 4], [6, 8]]`) | PASS |

Checker stdout:
```text
sum: 3 int64 () shares_memory: False
mul: [3 8] (2,) base_is_none: True shares_memory: False
inner: 11 int64 () shares_memory: False
outer: [[3, 4], [6, 8]] (2, 2) base_is_none: True shares_memory: False
R44-T039 check passed: extracted exercise 97 einsum operations match expected results.
```

## Temporary Mutant Verification (Reverted, Not Committed)
Mutant applied temporarily in `source/exercises100.ktx` (and regenerated into markdown):
replaced `np.einsum('i,j->ij', A, B)` with `np.einsum('i,j->ji', A, B)`.

Command: `python3 work/R44-T039/check.py` (exit code `1`)

Failure output:
```text
Traceback (most recent call last):
  File "/Users/lorddaksh/S & Ai project (1st year)/numpy-100/work/R44-T039/check.py", line 186, in <module>
    main()
  File "/Users/lorddaksh/S & Ai project (1st year)/numpy-100/work/R44-T039/check.py", line 178, in main
    assert_group(results[:4], a, b, "substituted primary einsum")
  File "/Users/lorddaksh/S & Ai project (1st year)/numpy-100/work/R44-T039/check.py", line 137, in assert_group
    np.testing.assert_array_equal(r_outer["value"], expected_outer)
  File "/Users/lorddaksh/Library/Python/3.9/lib/python/site-packages/numpy/_utils/__init__.py", line 85, in wrapper
    return fun(*args, **kwargs)
  File "/Users/lorddaksh/Library/Python/3.9/lib/python/site-packages/numpy/testing/_private/utils.py", line 1021, in assert_array_equal
    assert_array_compare(operator.__eq__, actual, desired, err_msg=err_msg,
  File "/Library/Developer/CommandLineTools/Library/Frameworks/Python.framework/Versions/3.9/lib/python/contextlib.py", line 79, in inner
    return func(*args, **kwds)
  File "/Users/lorddaksh/Library/Python/3.9/lib/python/site-packages/numpy/testing/_private/utils.py", line 885, in assert_array_compare
    raise AssertionError(msg)
AssertionError: 
Arrays are not equal

Mismatched elements: 2 / 4 (50%)
Max absolute difference among violations: 2
Max relative difference among violations: 0.5
 ACTUAL: array([[3, 6],
       [4, 8]])
 DESIRED: array([[3, 4],
       [6, 8]])
```
