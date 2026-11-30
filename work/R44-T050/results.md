# Exercise 73 verification (R44-T050)

## Tool versions
- Python: 3.13.0 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Pipeline & Mutation-Testing Verification
| Check | Input / Mutant | Expected | Actual | Status |
|---|---|---|---|---|
| Directed edges (pre-sort) | `[[0, 1, 2], [2, 1, 3]]` | 6 edges incl. `(1, 2)` & `(2, 1)` | `[[0, 1], [1, 2], [2, 0], [2, 1], [1, 3], [3, 2]]` | PASS |
| Endpoint normalization | `np.sort(edges, axis=1)` | `(2, 1) -> (1, 2)` | `[[0, 1], [1, 2], [0, 2], [1, 2], [1, 3], [2, 3]]` | PASS |
| Unique undirected edges | `np.unique(packed)` | 5 edges: `[(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]` | `[(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]` | PASS |
| Opposite winding invariance | `[[0, 1, 2], [2, 1, 0]]` | 3 edges: `[(0, 1), (0, 2), (1, 2)]` | `[(0, 1), (0, 2), (1, 2)]` | PASS |
| Mutant 1 (`omit_endpoint_sort`) | Remove `np.sort(edges, axis=1)` | Killed by assertion (6 edges != 5) | `fixture unique edges: 6 [(0, 1), (1, 2), (1, 3), (2, 0), (2, 1), (3, 2)]` -> KILLED | PASS |
| Mutant 2 (`zero_roll_shift`) | `np.roll(..., 0, axis=1)` | Killed by assertion | `fixture unique edges: 4 [(0, 0), (1, 1), (2, 2), (3, 3)]` -> KILLED | PASS |

## Published Example Output
```text
fixture unique edges: 5 [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]
[( 9, 20) ( 9, 67) ( 9, 72) (12, 58) (12, 88) (20, 72) (21, 36) (21, 83)
 (25, 37) (25, 77) (36, 83) (37, 77) (39, 65) (39, 87) (44, 47) (44, 64)
 (46, 81) (46, 88) (47, 64) (58, 88) (65, 87) (67, 67) (69, 79) (69, 80)
 (70, 87) (70, 88) (79, 80) (81, 88) (87, 88)]
```
