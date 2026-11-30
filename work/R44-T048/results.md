# Exercise 96 verification (R44-T048)

## Tool versions
- Python: 3.13.0 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Contract & Failure-Case Verification
| Case | Input | Expected | Actual | Status |
|---|---|---|---|---|
| Fixture unique rows | `[[1, 2], [1, 2], [2, 1]]` | `[[1, 2], [2, 1]]` (2 rows) | `[[1, 2], [2, 1]]` | PASS |
| Contract: sorted order | `[[2, 1], [1, 2], [2, 1]]` | Sorted `[[1, 2], [2, 1]]` (`idx=[1, 0]`) | `[[1, 2], [2, 1]]` | PASS |
| Source-order contrast | `Z_reordered[np.sort(idx)]` | `[[2, 1], [1, 2]]` | `[[2, 1], [1, 2]]` | PASS |
| Empty rows `(0, 2)` | `shape=(0, 2)` | `shape=(0, 2)` | `(0, 2)` | PASS |
| Zero columns `(2, 0)` | `shape=(2, 0)` | `axis=0 -> (1, 0)`, `void -> (0, 0)` | `(1, 0)` vs `(0, 0)` | PASS |
| Signed zero `-0.0` vs `0.0` | `[[-0.0, 1.0], [0.0, 1.0]]` | `axis=0 -> (1, 2)`, `void -> (2, 2)` | `(1, 2)` vs `(2, 2)` | PASS |
| Non-contiguous `.view()` | `Z[:, ::2].view(...)` without `ascontiguousarray` | `ValueError` | `ValueError` raised | PASS |
| Deliberate wrong output | Un-deduplicated fixture | Rejected by assertion | Rejected | PASS |

## Published Example Output
```text
fixture sorted: [[1, 2], [2, 1]]
reordered axis=0 (sorted): [[1, 2], [2, 1]]
empty (0,2): (0, 2)
zero-col (2,0) axis=0 vs void: (1, 0) (0, 0)
[[0 0 0]
 [0 1 0]
 [0 1 1]
 [1 1 0]
 [1 1 1]]
[[0 0 0]
 [0 1 0]
 [0 1 1]
 [1 1 0]
 [1 1 1]]
```
