# Exercise 49 verification

Tools used were Python 3.13.14, numpy 2.5.5, mdutils 1.8.1, nbformat 5.11.1.

## Inputs and expected behavior

The fixture contains the integers 0 through 99. The checker sets a low threshold and other nondefault options. It expects 100 displayed values, agreement with the list-based result, and restoration of every print option both on success and after a simulated formatting exception.

Expected stdout is checked using these assertions.

```python
lines = output.splitlines()
assert lines[-1] == "Same values: True", output
array_text = " ".join(lines[:-1]).strip()
assert array_text.startswith("[") and array_text.endswith("]"), output
assert array_text[1:-1].split() == [str(value) for value in range(100)], output
```

## Actual results

Run `python3 work/R44-T023/check.py` from the repository root after installing `requirements.txt`.
The checker ran the published example and exited 0.

```text
[ 0  1  2  3  4  5  6  7  8  9 10 11 12 13
 14 15 16 17 18 19 20 21 22 23 24 25 26 27
 28 29 30 31 32 33 34 35 36 37 38 39 40 41
 42 43 44 45 46 47 48 49 50 51 52 53 54 55
 56 57 58 59 60 61 62 63 64 65 66 67 68 69
 70 71 72 73 74 75 76 77 78 79 80 81 82 83
 84 85 86 87 88 89 90 91 92 93 94 95 96 97
 98 99]
Same values: True
All checks passed.
```

The repository generator regenerated the Markdown. Only exercise 49's sections changed. The regenerated notebooks matched the checked-in content after ignoring generated cell IDs.

## Deliberate failure

In temporary copies of both solution pages, changed `threshold=values.size` to `threshold=5`. The same checker exited 1 with an assertion failure.

```text

```
