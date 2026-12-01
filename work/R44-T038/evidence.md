# Exercise 2 Verification Evidence (R44-T038)

## Tool Versions
- Python: `Python 3.9.6`
- NumPy: `2.0.2`

## Inputs / Published Code Under Test
Extracted from `100_Numpy_exercises_with_solutions.md` / `100_Numpy_exercises_with_hints_with_solutions.md` (verified identical to `a2` in `source/exercises100.ktx`):
- `print(np.__version__)`
- `np.show_config()`

## Expected vs Actual Results (Real Example & Source Contract)
Command: `python3 work/R44-T038/check.py` (exit code `0`)

| Check | Expected | Actual (Observed) | Status |
|---|---|---|---|
| First printed line | Equals `np.version.version` (`2.0.2`) | `2.0.2` | PASS |
| Configuration output | Nonempty stdout after version line | 76 nonempty configuration lines | PASS |
| `np.version` vs `np.__version__` | `np.version` is a `module`; `np.__version__` is a `str == np.version.version` | `module`, `str`, `2.0.2 == 2.0.2` | PASS |
| `np.show_config()` return value | Prints to stdout and returns `None` | `ret is None`, `stdout` nonempty | PASS |
| `print(np.show_config())` pitfall | Prints config followed by `"None"` on last line | Last line == `'None'` | PASS |
| `np.show_config(mode="dicts")` contrast | Returns a `dict` and writes 0 chars to stdout | `isinstance(ret, dict)` (`True`), stdout len `0` | PASS |
| Unsupported mode (`mode="invalid"`) | Raises `AttributeError` | `AttributeError` | PASS |

Checker stdout:
```text
version=2.0.2 config_lines=76 default_ret=None dicts_ret=dict
R44-T038 check passed: extracted exercise 2 output and documented limitations verified.
```

## Temporary Mutant Verification (Reverted, Not Committed)
Mutant applied temporarily in `source/exercises100.ktx` (and regenerated into markdown):
replaced `np.show_config()` with `pass`.

Command: `python3 work/R44-T038/check.py` (exit code `1`)

Failure output:
```text
Traceback (most recent call last):
  File "work/R44-T038/check.py", line 152, in <module>
    main()
  File "work/R44-T038/check.py", line 82, in main
    assert len(lines) >= 2, (
AssertionError: Expected version line plus nonempty configuration output, got 1 line(s): ['2.0.2']
```
