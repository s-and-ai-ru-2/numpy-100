# Exercise 51 verification

Tools used were Python 3.13.14, numpy 2.5.5, mdutils 1.8.1, nbformat 5.11.1.

## Inputs and expected behavior

One record uses float64 position (1.25, -2.5) and color (0.25, 0.5, 0.75). The restored record must have the same shape, exact values, nested field names, field types, and dtype as the original.

Expected stdout is checked using these assertions.

```python
assert output.strip() == "[((1.25, -2.5), (0.25, 0.5, 0.75))]", output
```

## Actual results

Run `python3 work/R44-T025/check.py` from the repository root after installing `requirements.txt`.
The checker ran the published example and exited 0.

```text
[((1.25, -2.5), (0.25, 0.5, 0.75))]
All checks passed.
```

The repository generator regenerated the Markdown. Only exercise 51's sections changed. The regenerated notebooks matched the checked-in content after ignoring generated cell IDs.

## Deliberate failure

In temporary copies of both solution pages, changed `("g", np.float64)` to `("green", np.float64)`. The same checker exited 1 with an assertion failure.

```text
AssertionError
```
