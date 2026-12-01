# Evidence for R44-T036 — NumPy Exercise 4 Clarification

## Environment / Tool Versions

- `python3 --version`: `Python 3.9.6`
- `numpy.__version__`: `2.0.2`

## Inputs, Expected vs Actual Results

| Case | Input | Expected | Actual | Status |
| --- | --- | --- | --- | --- |
| Extracted `a4` example | `Z = np.zeros((10,10))` (from `source/exercises100.ktx`, synced to generated markdown) | stdout lines `['800 bytes', '800 bytes']` | `['800 bytes', '800 bytes']` | PASS |
| Default `(10, 10)` array | `np.zeros((10, 10))` | `dtype=float64`, `size=100`, `itemsize=8`, `nbytes=800`, `nbytes == size * itemsize` | `dtype=float64`, `size=100`, `itemsize=8`, `nbytes=800`, `800 == 100 * 8` | PASS |
| `(2, 3)` `int16` array | `np.zeros((2, 3), dtype=np.int16)` | `size=6`, `itemsize=2`, `nbytes=12`, `nbytes == size * itemsize` | `size=6`, `itemsize=2`, `nbytes=12`, `12 == 6 * 2` | PASS |
| `(2, 3)` `int64` array | `np.zeros((2, 3), dtype=np.int64)` | `size=6`, `itemsize=8`, `nbytes=48`, `nbytes == size * itemsize`, `4 * int16.nbytes` | `size=6`, `itemsize=8`, `nbytes=48`, `48 == 6 * 8`, `48 == 4 * 12` | PASS |

## Temporary One-Operation Mutant Check

- **Mutant applied (temporarily, not committed):** changed `total_bytes = num_elements * bytes_per_element` to `total_bytes = num_elements + bytes_per_element` in `source/exercises100.ktx` (`a4`) and regenerated markdown with `python3 generators.py`.
- **Command:** `python3 work/R44-T036/check.py`
- **Exit code:** `1`
- **Output:**
```text
FAIL: Line 1 mismatch: expected '800 bytes', got '108 bytes'
```
- **Revert:** Restored `total_bytes = num_elements * bytes_per_element` in `source/exercises100.ktx` and regenerated files via `python3 generators.py`.

## Final Passing Check Run

- **Command:** `python3 work/R44-T036/check.py`
- **Exit code:** `0`
- **Output:**
```text
PASS: All Exercise 4 checks passed.
  a4 stdout: ['800 bytes', '800 bytes']
  (10,10) float64: size=100, itemsize=8, nbytes=800
  (2,3) int16:     size=6, itemsize=2, nbytes=12
  (2,3) int64:     size=6, itemsize=8, nbytes=48
```
