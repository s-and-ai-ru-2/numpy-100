# Exercise 76 verification

Tools used were Python 3.13.14, numpy 2.5.5, mdutils 1.8.1, nbformat 5.11.1.

## Inputs and expected behavior

The required width-3 fixture has the three documented rows and shares memory. Six variations cover width one, full width, a stepped input, a reversed input, a singleton, and duplicate values. For both view methods, tests compare every value with direct slicing and check shape, memory sharing, and read-only status.

Expected stdout is checked using these assertions.

```python
assert output.splitlines() == [
    "[[0, 1, 2], [1, 2, 3], [2, 3, 4]]",
    "True",
], output
```

## Actual results

Run `python3 work/R44-T024/check.py` from the repository root after installing `requirements.txt`.
The checker ran the published example and exited 0.

```text
[[0, 1, 2], [1, 2, 3], [2, 3, 4]]
True
All checks passed.
```

The repository generator regenerated the Markdown. Only exercise 76's sections changed. The regenerated notebooks matched the checked-in content after ignoring generated cell IDs.

## Deliberate failure

In temporary copies of both solution pages, changed `shape=(a.size - width + 1, width)` to `shape=(a.size - width, width)`. The same checker exited 1 with an assertion failure.

```text
AssertionError:
 ACTUAL: array([[0, 1, 2],
 DESIRED: array([[0, 1, 2],
```
