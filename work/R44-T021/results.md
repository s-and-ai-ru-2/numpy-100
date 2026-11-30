# Exercise 60 verification

Tools used were Python 3.13.14, numpy 2.5.5, mdutils 1.8.1, nbformat 5.11.1.

## Inputs and expected behavior

The required two-row fixture has its only all-zero column at index 1. A second matrix with a single zero should return no index. The NaN fixture has one all-NaN column at index 2.

Expected stdout is checked using these assertions.

```python
assert output.splitlines() == ["[1]", "[]", "[False, False, True]"], output
```

## Actual results

Run `python3 work/R44-T021/check.py` from the repository root after installing `requirements.txt`.
The checker ran the published example and exited 0.

```text
[1]
[]
[False, False, True]
All checks passed.
```

The repository generator regenerated the Markdown. Only exercise 60's sections changed. The regenerated notebooks matched the checked-in content after ignoring generated cell IDs.

## Deliberate failure

In temporary copies of both solution pages, changed `(values == 0).all(axis=0)` to `(values == 0).any(axis=0)`. The same checker exited 1 with an assertion failure.

```text
AssertionError:
 ACTUAL: array([1])
 DESIRED: array([], dtype=float64)
```
