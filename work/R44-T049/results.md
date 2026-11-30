# Exercise 5 verification (R44-T049)

## Tool versions
- Python: 3.13.0 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Help Capture, Ufunc Behavior & Allocation Observations
| Check | Input / Experiment | Expected | Actual | Status |
|---|---|---|---|---|
| Ufunc identity | `np.add` | `isinstance(np.add, np.ufunc)` & `__name__ == 'add'` | `True`, `'add'` | PASS |
| CLI help capture | `python -c "import numpy; numpy.info(numpy.add)"` | Signature starts with `add(` (O(1) lookup) | `add(x1, x2, /, out=None, *, where=True, casting='same_kind', order='K', dtype=None, subok=True[, signature])` | PASS |
| Element-wise add | `np.add([1, 2], [3, 4])` | `[4, 6]` | `[4, 6]` | PASS |
| Copy vs buffer reuse | `out=None` vs `out=buf` | New array (`False`) vs alias (`True`) | `False` vs `True` | PASS |
| Space experiment (`N=100,000` float64) | `np.add(x, y)` vs `np.add(x, y, out=out_buf)` | `>= 800000` B vs `~0` B | `800096` B vs `0` B | PASS |
| Deliberate wrong op (`np.subtract`) | `[1, 2], [3, 4]` | Rejected by assertion | `[-2 -2]` rejected | PASS |

## Published Example Output
```text
ufunc: add | is ufunc: True
signature: add(x1, x2, /, out=None, *, where=True, casting='same_kind', order='K', dtype=None, subok=True[, signature])
add([1, 2], [3, 4]): [4 6]
new output shares memory with a: False
out=buf aliases buf: True
```
