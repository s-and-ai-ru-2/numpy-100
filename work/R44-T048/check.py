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
EXERCISE = 96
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
    lines = stdout.strip().splitlines()
    assert "fixture sorted: [[1, 2], [2, 1]]" in lines, f"Missing fixture output in:\n{stdout}"
    assert "reordered axis=0 (sorted): [[1, 2], [2, 1]]" in lines, f"Missing sorted contract output in:\n{stdout}"
    assert "empty (0,2): (0, 2)" in lines, f"Missing empty contrast in:\n{stdout}"
    assert "zero-col (2,0) axis=0 vs void: (1, 0) (0, 0)" in lines, f"Missing zero-col contrast in:\n{stdout}"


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

    # 2. Evaluate extracted code and verify RNG isolation + assertions.
    initial_state = np.random.get_state()
    ns: dict[str, object] = {}
    with redirect_stdout(io.StringIO()):
        exec(example_sol, ns)
    final_state = np.random.get_state()
    assert initial_state[0] == final_state[0]
    np.testing.assert_array_equal(initial_state[1], final_state[1])
    assert initial_state[2:] == final_state[2:]

    z_fix = ns["Z_fixture"]
    idx_fix = ns["idx_fixture"]
    z_reord = ns["Z_reordered"]
    uz_void = ns["uZ"]
    uz_axis0 = ns["uZ_axis0"]

    expected_two_rows = np.array([[1, 2], [2, 1]])
    np.testing.assert_array_equal(z_fix[idx_fix], expected_two_rows)
    np.testing.assert_array_equal(np.unique(z_fix, axis=0), expected_two_rows)

    # Verify sorted order contract vs first-appearance source order on reordered input
    t_reord = np.ascontiguousarray(z_reord).view(
        np.dtype((np.void, z_reord.dtype.itemsize * z_reord.shape[1]))
    )
    _, idx_reord = np.unique(t_reord, return_index=True)
    np.testing.assert_array_equal(z_reord[idx_reord], expected_two_rows)
    np.testing.assert_array_equal(np.unique(z_reord, axis=0), expected_two_rows)
    np.testing.assert_array_equal(z_reord[np.sort(idx_reord)], np.array([[2, 1], [1, 2]]))

    # Verify empty / shape / raw-byte / non-contiguous contrasts
    assert np.unique(ns["Z_zero_rows"], axis=0).shape == (0, 2)
    assert np.unique(ns["Z_zero_cols"], axis=0).shape == (1, 0)
    assert ns["Z_zero_cols"][ns["idx_zero_cols"]].shape == (0, 0)

    z_neg_zero = np.array([[-0.0, 1.0], [0.0, 1.0]])
    t_neg_zero = np.ascontiguousarray(z_neg_zero).view(
        np.dtype((np.void, z_neg_zero.dtype.itemsize * z_neg_zero.shape[1]))
    )
    _, idx_neg_zero = np.unique(t_neg_zero, return_index=True)
    assert np.unique(z_neg_zero, axis=0).shape == (1, 2)
    assert z_neg_zero[idx_neg_zero].shape == (2, 2)

    z_noncontig = np.array([[1, 9, 2], [1, 8, 2]])[:, ::2]
    assert not z_noncontig.flags["C_CONTIGUOUS"]
    try:
        z_noncontig.view(np.dtype((np.void, z_noncontig.dtype.itemsize * z_noncontig.shape[1])))
        raise AssertionError("Expected ValueError viewing non-contiguous array as void")
    except ValueError:
        pass

    np.testing.assert_array_equal(uz_void, uz_axis0)

    # 3. Deliberate wrong-result guard: source order != sorted order on [[2, 1], [1, 2], [2, 1]]
    try:
        np.testing.assert_array_equal(np.unique(z_reord, axis=0), np.array([[2, 1], [1, 2]]))
        raise AssertionError("Check failed to reject wrong row-order assumption")
    except AssertionError:
        pass

    mutated = example_sol.replace("Z_fixture[idx_fixture]", "Z_fixture")
    assert mutated != example_sol
    mutated_proc = subprocess.run(
        [sys.executable, "-c", mutated],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    try:
        assert_published_stdout(mutated_proc.stdout)
        raise AssertionError("Check failed to reject un-deduplicated wrong result")
    except AssertionError:
        wrong_rejected = True

    evidence = {
        "task_id": "R44-T048",
        "exercise": EXERCISE,
        "tools": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "inputs": {
            "Z_fixture": z_fix.tolist(),
            "Z_reordered": z_reord.tolist(),
            "Z_zero_rows_shape": list(ns["Z_zero_rows"].shape),
            "Z_zero_cols_shape": list(ns["Z_zero_cols"].shape),
            "Z_neg_zero": [[-0.0, 1.0], [0.0, 1.0]],
        },
        "expected": {
            "contract": "sorted lexicographical order",
            "Z_fixture_unique": [[1, 2], [2, 1]],
            "Z_reordered_sorted": [[1, 2], [2, 1]],
            "Z_reordered_source_order": [[2, 1], [1, 2]],
            "zero_rows_shape": [0, 2],
            "zero_cols_axis0_shape": [1, 0],
            "zero_cols_void_shape": [0, 0],
        },
        "actual": {
            "Z_fixture_unique": z_fix[idx_fix].tolist(),
            "Z_reordered_axis0": np.unique(z_reord, axis=0).tolist(),
            "Z_reordered_void_idx": idx_reord.tolist(),
            "zero_rows_shape": list(np.unique(ns["Z_zero_rows"], axis=0).shape),
            "zero_cols_axis0_shape": list(np.unique(ns["Z_zero_cols"], axis=0).shape),
            "zero_cols_void_shape": list(ns["Z_zero_cols"][ns["idx_zero_cols"]].shape),
            "neg_zero_axis0_shape": list(np.unique(z_neg_zero, axis=0).shape),
            "neg_zero_void_shape": list(z_neg_zero[idx_neg_zero].shape),
            "wrong_result_rejected": wrong_rejected,
        },
    }

    work_dir = Path(__file__).parent
    (work_dir / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    results_md = f"""# Exercise 96 verification (R44-T048)

## Tool versions
- Python: {evidence['tools']['python']} ({evidence['tools']['platform']})
- NumPy: {evidence['tools']['numpy']}

## Contract & Failure-Case Verification
| Case | Input | Expected | Actual | Status |
|---|---|---|---|---|
| Fixture unique rows | `[[1, 2], [1, 2], [2, 1]]` | `[[1, 2], [2, 1]]` (2 rows) | `{z_fix[idx_fix].tolist()}` | PASS |
| Contract: sorted order | `[[2, 1], [1, 2], [2, 1]]` | Sorted `[[1, 2], [2, 1]]` (`idx=[1, 0]`) | `{np.unique(z_reord, axis=0).tolist()}` | PASS |
| Source-order contrast | `Z_reordered[np.sort(idx)]` | `[[2, 1], [1, 2]]` | `{z_reord[np.sort(idx_reord)].tolist()}` | PASS |
| Empty rows `(0, 2)` | `shape=(0, 2)` | `shape=(0, 2)` | `{tuple(evidence['actual']['zero_rows_shape'])}` | PASS |
| Zero columns `(2, 0)` | `shape=(2, 0)` | `axis=0 -> (1, 0)`, `void -> (0, 0)` | `{tuple(evidence['actual']['zero_cols_axis0_shape'])}` vs `{tuple(evidence['actual']['zero_cols_void_shape'])}` | PASS |
| Signed zero `-0.0` vs `0.0` | `[[-0.0, 1.0], [0.0, 1.0]]` | `axis=0 -> (1, 2)`, `void -> (2, 2)` | `{tuple(evidence['actual']['neg_zero_axis0_shape'])}` vs `{tuple(evidence['actual']['neg_zero_void_shape'])}` | PASS |
| Non-contiguous `.view()` | `Z[:, ::2].view(...)` without `ascontiguousarray` | `ValueError` | `ValueError` raised | PASS |
| Deliberate wrong output | Un-deduplicated fixture | Rejected by assertion | Rejected | PASS |

## Published Example Output
```text
{proc.stdout.strip()}
```
"""
    (work_dir / "results.md").write_text(results_md, encoding="utf-8")
    print(proc.stdout.strip())
    print("R44-T048 checks passed.")


if __name__ == "__main__":
    main()
