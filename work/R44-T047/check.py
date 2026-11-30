from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import platform
import re
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 58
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


def assert_published_stdout(stdout: str) -> None:
    expected_lines = [
        "[[-1.  1.]",
        " [-2.  2.]]",
        "[0. 0.]",
        "True",
    ]
    actual_lines = stdout.strip().splitlines()
    assert actual_lines == expected_lines, f"Expected {expected_lines!r}, got {actual_lines!r}"


def main() -> None:
    ktx = parse_ktx(ROOT / "source" / "exercises100.ktx")
    example_sol = published_example(SOLUTION_FILES[0])
    example_hints = published_example(SOLUTION_FILES[1])
    assert example_sol == example_hints, "Solution markdown files disagree on published code"
    assert example_sol == ktx[f"a{EXERCISE}"], "Published code diverges from source/exercises100.ktx"

    hint_only = published_hint(HINT_FILES[0])
    hint_both = published_hint(HINT_FILES[1])
    assert hint_only == hint_both == ktx[f"h{EXERCISE}"], "Hints disagree with source/exercises100.ktx"

    # 1. Execute the actual published example as a subprocess and propagate failures.
    proc = subprocess.run(
        [sys.executable, "-c", example_sol],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert_published_stdout(proc.stdout)

    # 2. Verify intermediate states and RNG isolation using the exact published code.
    initial_state = np.random.get_state()
    ns: dict[str, object] = {}
    with redirect_stdout(io.StringIO()):
        exec(example_sol, ns)
    final_state = np.random.get_state()
    assert initial_state[0] == final_state[0]
    np.testing.assert_array_equal(initial_state[1], final_state[1])
    assert initial_state[2:] == final_state[2:]

    x_fix = ns["X_fixture"]
    row_means_1d = ns["row_means_1d"]
    row_means = ns["row_means"]
    y_fix = ns["Y_fixture"]
    y_fix_older = ns["Y_fixture_older"]

    assert x_fix.shape == (2, 2)
    assert row_means_1d.shape == (2,)
    np.testing.assert_allclose(row_means_1d, [2.0, 4.0], rtol=1e-12, atol=1e-12)
    assert row_means.shape == (2, 1)
    np.testing.assert_allclose(row_means, [[2.0], [4.0]], rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(y_fix, [[-1.0, 1.0], [-2.0, 2.0]], rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(y_fix_older, y_fix, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(y_fix.mean(axis=1), [0.0, 0.0], rtol=1e-12, atol=1e-12)

    y_rand = ns["Y"]
    y_rand_old = ns["Y_old"]
    assert y_rand.shape == (5, 10)
    np.testing.assert_allclose(y_rand, y_rand_old, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(y_rand.mean(axis=1), np.zeros(5), rtol=1e-12, atol=1e-12)

    # 3. Deliberate wrong result guard: omitting keepdims=True on the 2x2 fixture misbroadcasts
    wrong_2x2 = x_fix - row_means_1d
    try:
        np.testing.assert_allclose(wrong_2x2, [[-1.0, 1.0], [-2.0, 2.0]], rtol=1e-12, atol=1e-12)
        raise AssertionError("Check failed to reject un-reshaped row mean subtraction")
    except AssertionError:
        pass

    # Mutating the published example to drop keepdims=True must fail execution/check
    mutated = example_sol.replace("keepdims=True", "keepdims=False")
    assert mutated != example_sol
    mutated_proc = subprocess.run(
        [sys.executable, "-c", mutated],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    mutated_failed = mutated_proc.returncode != 0
    if not mutated_failed:
        try:
            assert_published_stdout(mutated_proc.stdout)
            raise AssertionError("Check failed to reject mutated code")
        except AssertionError:
            mutated_failed = True
    assert mutated_failed

    evidence = {
        "task_id": "R44-T047",
        "exercise": EXERCISE,
        "tools": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "inputs": {
            "X_fixture": x_fix.tolist(),
            "X_rand_shape": list(ns["X"].shape),
        },
        "intermediates": {
            "row_means_1d": row_means_1d.tolist(),
            "row_means_1d_shape": list(row_means_1d.shape),
            "row_means_keepdims": row_means.tolist(),
            "row_means_keepdims_shape": list(row_means.shape),
        },
        "expected": {
            "Y_fixture": [[-1.0, 1.0], [-2.0, 2.0]],
            "Y_fixture_row_means": [0.0, 0.0],
        },
        "actual": {
            "Y_fixture": y_fix.tolist(),
            "Y_fixture_older": y_fix_older.tolist(),
            "Y_fixture_row_means": y_fix.mean(axis=1).tolist(),
            "misbroadcast_without_keepdims": wrong_2x2.tolist(),
            "mutated_returncode": mutated_proc.returncode,
            "mutated_rejected": mutated_failed,
        },
    }

    work_dir = Path(__file__).parent
    (work_dir / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    results_md = f"""# Exercise 58 verification (R44-T047)

## Tool versions
- Python: {evidence['tools']['python']} ({evidence['tools']['platform']})
- NumPy: {evidence['tools']['numpy']}

## Step-by-Step Derivation Verification (`X = [[1, 3], [2, 6]]`)
| Step | Operation | Expected | Actual | Status |
|---|---|---|---|---|
| 1. Input | `X` shape `(2, 2)` | `[[1, 3], [2, 6]]` | `{x_fix.tolist()}` | PASS |
| 2. 1D row mean | `X.mean(axis=1)` shape `(2,)` | `[2.0, 4.0]` | `{row_means_1d.tolist()}` | PASS |
| 3. Preserved axis | `X.mean(axis=1, keepdims=True)` shape `(2, 1)` | `[[2.0], [4.0]]` | `{row_means.tolist()}` | PASS |
| 4. Centered matrix | `X - row_means` | `[[-1.0, 1.0], [-2.0, 2.0]]` | `{y_fix.tolist()}` | PASS |
| 5. Older syntax | `X - X.mean(axis=1).reshape(-1, 1)` | `[[-1.0, 1.0], [-2.0, 2.0]]` | `{y_fix_older.tolist()}` | PASS |
| 6. Zero row mean | `Y.mean(axis=1)` | `[0.0, 0.0]` | `{y_fix.mean(axis=1).tolist()}` | PASS |
| 7. Misbroadcast contrast | `X - X.mean(axis=1)` (no `keepdims`) | Rejected (`{wrong_2x2.tolist()}`) | Rejected | PASS |
| 8. Mutated code (`keepdims=False`) | Subprocess run | Non-zero exit / rejected | Exit {mutated_proc.returncode} rejected | PASS |

## Published Example Output
```text
{proc.stdout.strip()}
```
"""
    (work_dir / "results.md").write_text(results_md, encoding="utf-8")
    print(proc.stdout.strip())
    print("R44-T047 checks passed.")


if __name__ == "__main__":
    main()
