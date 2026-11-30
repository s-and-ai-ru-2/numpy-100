from pathlib import Path
import json
import platform
import re
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 33
SOLUTION_FILES = (
    "100_Numpy_exercises_with_solutions.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)
HINT_FILES = (
    "100_Numpy_exercises_with_hints.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)


def parse_ktx(path: Path) -> dict[str, str]:
    blocks: dict[str, str] = {}
    key = ""
    buf: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        if line.startswith("<"):
            if key:
                blocks[key] = "".join(buf).strip()
            key = line[1:].strip()
            buf = []
        else:
            buf.append(line)
    if key:
        blocks[key] = "".join(buf).strip()
    return blocks


def extract_section(filename: str) -> str:
    text = (ROOT / filename).read_text(encoding="utf-8")
    heading = re.compile(rf"(?m)^#### {EXERCISE}\. .+\n")
    matches = list(heading.finditer(text))
    assert len(matches) == 1, f"Expected 1 heading match for exercise {EXERCISE} in {filename}"
    return re.split(r"(?m)^#### \d+\. ", text[matches[0].end():], maxsplit=1)[0]


def published_example(filename: str) -> str:
    section = extract_section(filename)
    code_blocks = re.findall(r"(?ms)^```python\n(.*?)^```\s*$", section)
    assert len(code_blocks) == 1, f"Expected 1 python code block in {filename}"
    return code_blocks[0].strip()


def published_hint(filename: str) -> str:
    section = extract_section(filename)
    hints = re.findall(r"(?m)^`([^`\n]+)`\s*$", section)
    assert len(hints) == 1, f"Expected 1 inline hint in {filename}"
    return hints[0].strip()


def assert_expected_output(stdout: str) -> None:
    lines = [line.strip() for line in stdout.strip().splitlines() if line.strip()]
    expected = "yesterday=2024-02-29, today=2024-03-01, tomorrow=2024-03-02"
    assert lines == [expected], f"Expected [{expected!r}], got {lines!r}"


def main() -> None:
    ktx = parse_ktx(ROOT / "source" / "exercises100.ktx")
    example_sol = published_example(SOLUTION_FILES[0])
    example_hints = published_example(SOLUTION_FILES[1])
    assert example_sol == example_hints, "Solution markdown files disagree on published code"
    assert example_sol == ktx[f"a{EXERCISE}"], "Published code diverges from source/exercises100.ktx"

    hint_only = published_hint(HINT_FILES[0])
    hint_both = published_hint(HINT_FILES[1])
    assert hint_only == hint_both == ktx[f"h{EXERCISE}"], "Hints disagree with source/exercises100.ktx"

    # Execute the actual published example as a subprocess and propagate failures.
    proc = subprocess.run(
        [sys.executable, "-c", example_sol],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert_expected_output(proc.stdout)

    # Verify extracted symbols, dtypes, and preserved default ('today') behavior.
    ns: dict[str, object] = {}
    exec(example_sol, ns)
    adjacent_dates = ns["adjacent_dates"]

    y, t, tm = ns["yesterday"], ns["today"], ns["tomorrow"]
    np.testing.assert_equal(y, np.datetime64("2024-02-29"))
    np.testing.assert_equal(t, np.datetime64("2024-03-01"))
    np.testing.assert_equal(tm, np.datetime64("2024-03-02"))
    assert y.dtype == np.dtype("datetime64[D]")
    assert t.dtype == np.dtype("datetime64[D]")
    assert tm.dtype == np.dtype("datetime64[D]")

    # Non-leap year and year-rollover checks
    np.testing.assert_equal(
        adjacent_dates("2023-03-01"),
        (np.datetime64("2023-02-28"), np.datetime64("2023-03-01"), np.datetime64("2023-03-02")),
    )
    np.testing.assert_equal(
        adjacent_dates("2024-01-01"),
        (np.datetime64("2023-12-31"), np.datetime64("2024-01-01"), np.datetime64("2024-01-02")),
    )

    # Default call preserves np.datetime64('today') behavior
    dy, dt, dtm = adjacent_dates()
    expected_today = np.datetime64("today")
    np.testing.assert_equal(dt, expected_today)
    np.testing.assert_equal(dy, expected_today - np.timedelta64(1, "D"))
    np.testing.assert_equal(dtm, expected_today + np.timedelta64(1, "D"))

    # Deliberate wrong-result guard: mutating the step to 2 days must fail output check
    mutated = example_sol.replace("np.timedelta64(1, 'D')", "np.timedelta64(2, 'D')")
    assert mutated != example_sol, "Mutant construction failed"
    mutated_proc = subprocess.run(
        [sys.executable, "-c", mutated],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    try:
        assert_expected_output(mutated_proc.stdout)
    except AssertionError:
        wrong_rejected = True
    else:
        raise AssertionError("Check failed to reject deliberate wrong result")

    evidence = {
        "task_id": "R44-T046",
        "exercise": EXERCISE,
        "tools": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "inputs": {
            "injected_today": "2024-03-01",
            "non_leap_today": "2023-03-01",
            "year_boundary_today": "2024-01-01",
        },
        "expected": {
            "yesterday": "2024-02-29",
            "today": "2024-03-01",
            "tomorrow": "2024-03-02",
            "dtype": "datetime64[D]",
        },
        "actual": {
            "stdout": proc.stdout.strip(),
            "yesterday": str(y),
            "today": str(t),
            "tomorrow": str(tm),
            "dtype": str(t.dtype),
            "mutated_stdout": mutated_proc.stdout.strip(),
            "wrong_result_rejected": wrong_rejected,
        },
    }

    work_dir = Path(__file__).parent
    (work_dir / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    results_md = f"""# Exercise 33 verification (R44-T046)

## Tool versions
- Python: {evidence['tools']['python']} ({evidence['tools']['platform']})
- NumPy: {evidence['tools']['numpy']}

## Inputs, Expected vs Actual
| Case | Input | Expected | Actual | Status |
|---|---|---|---|---|
| Injected leap-year date | `2024-03-01` | `yesterday=2024-02-29, today=2024-03-01, tomorrow=2024-03-02` | `{proc.stdout.strip()}` | PASS |
| Scalar dtypes | `2024-03-01` | `datetime64[D]` | `{t.dtype}` | PASS |
| Non-leap boundary | `2023-03-01` | `2023-02-28, 2023-03-01, 2023-03-02` | `2023-02-28, 2023-03-01, 2023-03-02` | PASS |
| Year rollover | `2024-01-01` | `2023-12-31, 2024-01-01, 2024-01-02` | `2023-12-31, 2024-01-01, 2024-01-02` | PASS |
| Deliberate wrong step (`2 D`) | `2024-03-01` | Rejected by assertion | `{mutated_proc.stdout.strip()}` rejected | PASS |

## Published Example
```python
{example_sol}
```
"""
    (work_dir / "results.md").write_text(results_md, encoding="utf-8")
    print(proc.stdout.strip())
    print("R44-T046 checks passed.")


if __name__ == "__main__":
    main()
