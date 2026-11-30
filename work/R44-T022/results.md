# Exercise 1 verification

Tools used were Python 3.13.14, numpy 2.5.5, mdutils 1.8.1, nbformat 5.11.1.

## Inputs and expected behavior

The alias must be the NumPy module. The default start and step are 0 and 1. Stop 3 yields [0, 1, 2]. At stop 0 there are no values to emit.

Expected stdout is checked using these assertions.

```python
assert output.splitlines() == ["[0, 1, 2]", "[]"], output
```

## Actual results

Run `python3 work/R44-T022/check.py` from the repository root after installing `requirements.txt`.
The checker ran the published example and exited 0.

```text
[0, 1, 2]
[]
All checks passed.
```

The repository generator regenerated the Markdown. Only exercise 1's sections changed. The regenerated notebooks matched the checked-in content after ignoring generated cell IDs.

## Deliberate failure

In temporary copies of both solution pages, changed `print(np.arange(0).tolist())` to `print(np.arange(1).tolist())`. The same checker exited 1 with an assertion failure.

```text
AssertionError: [0, 1, 2]
```
