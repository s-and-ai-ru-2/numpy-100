# Exercise 58 verification (R44-T047)

## Tool versions
- Python: 3.13.0 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Step-by-Step Derivation Verification (`X = [[1, 3], [2, 6]]`)
| Step | Operation | Expected | Actual | Status |
|---|---|---|---|---|
| 1. Input | `X` shape `(2, 2)` | `[[1, 3], [2, 6]]` | `[[1, 3], [2, 6]]` | PASS |
| 2. 1D row mean | `X.mean(axis=1)` shape `(2,)` | `[2.0, 4.0]` | `[2.0, 4.0]` | PASS |
| 3. Preserved axis | `X.mean(axis=1, keepdims=True)` shape `(2, 1)` | `[[2.0], [4.0]]` | `[[2.0], [4.0]]` | PASS |
| 4. Centered matrix | `X - row_means` | `[[-1.0, 1.0], [-2.0, 2.0]]` | `[[-1.0, 1.0], [-2.0, 2.0]]` | PASS |
| 5. Older syntax | `X - X.mean(axis=1).reshape(-1, 1)` | `[[-1.0, 1.0], [-2.0, 2.0]]` | `[[-1.0, 1.0], [-2.0, 2.0]]` | PASS |
| 6. Zero row mean | `Y.mean(axis=1)` | `[0.0, 0.0]` | `[0.0, 0.0]` | PASS |
| 7. Misbroadcast contrast | `X - X.mean(axis=1)` (no `keepdims`) | Rejected (`[[-1.0, -1.0], [0.0, 2.0]]`) | Rejected | PASS |
| 8. Mutated code (`keepdims=False`) | Subprocess run | Non-zero exit / rejected | Exit 1 rejected | PASS |

## Published Example Output
```text
[[-1.  1.]
 [-2.  2.]]
[0. 0.]
True
```
