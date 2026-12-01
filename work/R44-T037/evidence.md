# Exercise 98 Verification Evidence (R44-T037)

## Tool Versions
- Python: `Python 3.9.6`
- NumPy: `2.0.2`

## Inputs
- Fixture path `(0,0) -> (2,0) -> (2,2)` with 5 equidistant samples:
  - `x = np.array([0., 2., 2.])`
  - `y = np.array([0., 0., 2.])`
  - `r_int = np.linspace(0, r.max(), 5)`
- Unmodified spiral example (`phi = np.arange(0, 10*np.pi, 0.1)`, `a = 1`, `200` samples)

## Expected vs Actual Results (Real Example)
Command: `python3 work/R44-T037/check.py` (exit code `0`)

| Check | Input / Operation | Expected | Actual | Status |
|---|---|---|---|---|
| Segment deltas | `np.diff(x)`, `np.diff(y)` | `[2.0, 0.0]`, `[0.0, 2.0]` | `[2.0, 0.0]`, `[0.0, 2.0]` | PASS |
| Segment lengths | `dr = (np.diff(x)**2 + np.diff(y)**2)**.5` | `[2.0, 2.0]` | `[2.0, 2.0]` | PASS |
| Cumulative distance | `r = np.zeros_like(x); r[1:] = np.cumsum(dr)` | `[0.0, 2.0, 4.0]` | `[0.0, 2.0, 4.0]` | PASS |
| Equidistant distances | `r_int = np.linspace(0, r.max(), 5)` | `[0.0, 1.0, 2.0, 3.0, 4.0]` | `[0.0, 1.0, 2.0, 3.0, 4.0]` | PASS |
| Interpolated coords | `np.interp(r_int, r, x)`, `np.interp(r_int, r, y)` | `[0.0, 1.0, 2.0, 2.0, 2.0]`, `[0.0, 0.0, 0.0, 1.0, 2.0]` | `[0.0, 1.0, 2.0, 2.0, 2.0]`, `[0.0, 0.0, 0.0, 1.0, 2.0]` | PASS |
| Sampled path points | `zip(x_int, y_int)` | `(0,0),(1,0),(2,0),(2,1),(2,2)` | `[(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (2.0, 1.0), (2.0, 2.0)]` | PASS |
| Original 200-sample run | `np.linspace(0, r.max(), 200)` | `len == 200`, `r_int[0] == 0.0`, `r_int[-1] == r.max()` | `len == 200`, `r_int[0] == 0.0`, `r_int[-1] == 495.0898271858012` | PASS |

Checker stdout:
```text
fixture points: [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (2.0, 1.0), (2.0, 2.0)]
original 200-sample r_int[0]=0.0 r_int[-1]=495.089827
R44-T037 check passed: fixture derivation and 200-sample example verified.
```

## Temporary Mutant Verification (Reverted, Not Committed)
Mutant applied temporarily in `source/exercises100.ktx` (and regenerated into markdown):
replaced `r[1:] = np.cumsum(dr)` with `r[1:] = dr`.

Command: `python3 work/R44-T037/check.py` (exit code `1`)

Failure output:
```text
Traceback (most recent call last):
  File "work/R44-T037/check.py", line 150, in <module>
    main()
  File "work/R44-T037/check.py", line 126, in main
    assert np.allclose(fix["r"], [0.0, 2.0, 4.0]), f"Unexpected r: {fix['r']}"
AssertionError: Unexpected r: [0.0, 2.0, 2.0]
```
