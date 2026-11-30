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
EXERCISE = 73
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
    expected_prefix = "fixture unique edges: 5 [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]"
    lines = stdout.strip().splitlines()
    assert lines and lines[0] == expected_prefix, (
        f"Expected first line {expected_prefix!r}, got {lines[:1]!r}"
    )


def run_mutant_check(example_sol: str, target: str, replacement: str, label: str) -> dict[str, object]:
    mutated = example_sol.replace(target, replacement, 1)
    assert mutated != example_sol, f"Failed to construct mutant: {label}"
    proc = subprocess.run(
        [sys.executable, "-c", mutated],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    killed = proc.returncode != 0
    if not killed:
        try:
            assert_published_stdout(proc.stdout)
        except AssertionError:
            killed = True
    assert killed, f"Mutant {label} survived!"
    return {
        "label": label,
        "killed": killed,
        "returncode": proc.returncode,
        "first_line": proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else "",
    }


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

    # 2. Evaluate extracted code and verify intermediate arrays, edge set, and RNG isolation.
    initial_state = np.random.get_state()
    ns: dict[str, object] = {}
    with redirect_stdout(io.StringIO()):
        exec(example_sol, ns)
    final_state = np.random.get_state()
    assert initial_state[0] == final_state[0]
    np.testing.assert_array_equal(initial_state[1], final_state[1])
    assert initial_state[2:] == final_state[2:]

    unique_undirected_edges = ns["unique_undirected_edges"]
    faces_fix = ns["fixture_faces"]
    g_fix = ns["G_fixture"]

    directed = np.roll(faces_fix.repeat(2, axis=1), -1, axis=1).reshape(len(faces_fix) * 3, 2)
    np.testing.assert_array_equal(
        directed,
        np.array([[0, 1], [1, 2], [2, 0], [2, 1], [1, 3], [3, 2]]),
    )
    normalized = np.sort(directed, axis=1)
    np.testing.assert_array_equal(
        normalized,
        np.array([[0, 1], [1, 2], [0, 2], [1, 2], [1, 3], [2, 3]]),
    )

    expected_edges = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]
    assert len(g_fix) == 5
    assert g_fix.tolist() == expected_edges

    # Opposite-winding identical triangles still yield only 3 unique undirected edges
    opposite_winding = np.array([[0, 1, 2], [2, 1, 0]])
    assert unique_undirected_edges(opposite_winding).tolist() == [(0, 1), (0, 2), (1, 2)]

    # 3. Temporary one-operation mutants (evaluated in-memory, never committed)
    mutant_no_sort = run_mutant_check(
        example_sol,
        "edges = np.sort(edges, axis=1)",
        "edges = edges  # temporary mutant: omit endpoint normalization",
        "omit_endpoint_sort",
    )
    mutant_bad_roll = run_mutant_check(
        example_sol,
        "np.roll(faces.repeat(2, axis=1), -1, axis=1)",
        "np.roll(faces.repeat(2, axis=1), 0, axis=1)",
        "zero_roll_shift",
    )

    evidence = {
        "task_id": "R44-T050",
        "exercise": EXERCISE,
        "tools": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "inputs": {
            "fixture_faces": faces_fix.tolist(),
            "opposite_winding_faces": opposite_winding.tolist(),
        },
        "intermediates": {
            "directed_edges": directed.tolist(),
            "normalized_edges": normalized.tolist(),
        },
        "expected": {
            "fixture_unique_count": 5,
            "fixture_unique_edges": [list(e) for e in expected_edges],
        },
        "actual": {
            "fixture_unique_count": len(g_fix),
            "fixture_unique_edges": [list(e) for e in g_fix.tolist()],
            "mutants": [mutant_no_sort, mutant_bad_roll],
        },
    }

    work_dir = Path(__file__).parent
    (work_dir / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    results_md = f"""# Exercise 73 verification (R44-T050)

## Tool versions
- Python: {evidence['tools']['python']} ({evidence['tools']['platform']})
- NumPy: {evidence['tools']['numpy']}

## Pipeline & Mutation-Testing Verification
| Check | Input / Mutant | Expected | Actual | Status |
|---|---|---|---|---|
| Directed edges (pre-sort) | `[[0, 1, 2], [2, 1, 3]]` | 6 edges incl. `(1, 2)` & `(2, 1)` | `{directed.tolist()}` | PASS |
| Endpoint normalization | `np.sort(edges, axis=1)` | `(2, 1) -> (1, 2)` | `{normalized.tolist()}` | PASS |
| Unique undirected edges | `np.unique(packed)` | 5 edges: `{expected_edges}` | `{g_fix.tolist()}` | PASS |
| Opposite winding invariance | `[[0, 1, 2], [2, 1, 0]]` | 3 edges: `[(0, 1), (0, 2), (1, 2)]` | `{unique_undirected_edges(opposite_winding).tolist()}` | PASS |
| Mutant 1 (`omit_endpoint_sort`) | Remove `np.sort(edges, axis=1)` | Killed by assertion (6 edges != 5) | `{mutant_no_sort['first_line']}` -> KILLED | PASS |
| Mutant 2 (`zero_roll_shift`) | `np.roll(..., 0, axis=1)` | Killed by assertion | `{mutant_bad_roll['first_line']}` -> KILLED | PASS |

## Published Example Output
```text
{proc.stdout.strip()}
```
"""
    (work_dir / "results.md").write_text(results_md, encoding="utf-8")
    print(proc.stdout.strip())
    print("R44-T050 checks passed (all temporary mutants killed).")


if __name__ == "__main__":
    main()
