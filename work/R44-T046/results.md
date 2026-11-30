# Exercise 33 verification (R44-T046)

## Tool versions
- Python: 3.13.0 (macOS-27.2.1-arm64-arm-64bit-Mach-O)
- NumPy: 2.5.5

## Inputs, Expected vs Actual
| Case | Input | Expected | Actual | Status |
|---|---|---|---|---|
| Injected leap-year date | `2024-03-01` | `yesterday=2024-02-29, today=2024-03-01, tomorrow=2024-03-02` | `yesterday=2024-02-29, today=2024-03-01, tomorrow=2024-03-02` | PASS |
| Scalar dtypes | `2024-03-01` | `datetime64[D]` | `datetime64[D]` | PASS |
| Non-leap boundary | `2023-03-01` | `2023-02-28, 2023-03-01, 2023-03-02` | `2023-02-28, 2023-03-01, 2023-03-02` | PASS |
| Year rollover | `2024-01-01` | `2023-12-31, 2024-01-01, 2024-01-02` | `2023-12-31, 2024-01-01, 2024-01-02` | PASS |
| Deliberate wrong step (`2 D`) | `2024-03-01` | Rejected by assertion | `yesterday=2024-02-28, today=2024-03-01, tomorrow=2024-03-03` rejected | PASS |

## Published Example
```python
import numpy as np


def adjacent_dates(reference_day=None):
    # 'today' queries the local machine calendar date at day precision ('D');
    # passing an ISO-8601 date string injects a deterministic date instead.
    today = (
        np.datetime64('today')
        if reference_day is None
        else np.datetime64(reference_day, 'D')
    )
    one_day = np.timedelta64(1, 'D')

    # Calendar-aware datetime64[D] +/- timedelta64[D] handles leap days and month rollovers.
    yesterday = today - one_day
    tomorrow = today + one_day
    return yesterday, today, tomorrow


# Concrete leap-year example (inject today = '2024-03-01'):
# intermediate today     -> 2024-03-01 (dtype: datetime64[D])
# intermediate one_day   -> 1 days     (dtype: timedelta64[D])
# resulting yesterday    -> 2024-02-29 (leap day handled automatically)
# resulting tomorrow     -> 2024-03-02
yesterday, today, tomorrow = adjacent_dates('2024-03-01')
print(f"yesterday={yesterday}, today={today}, tomorrow={tomorrow}")
```
