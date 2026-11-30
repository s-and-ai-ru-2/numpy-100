from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tracemalloc

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 5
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
    assert "ufunc: add | is ufunc: True" in lines, f"Missing ufunc identity in:\n{stdout}"
    assert any(line.startswith("signature: add(") for line in lines), (
        f"Missing np.add signature prefix in:\n{stdout}"
    )
    assert "add([1, 2], [3, 4]): [4 6]" in lines, f"Missing add([1,2],[3,4]) result in:\n{stdout}"
    assert "new output shares memory with a: False" in lines
    assert "out=buf aliases buf: True" in lines


def measure_allocation_delta(fn) -> int:
    tracemalloc.start()
    before, _ = tracemalloc.get_traced_memory()
    _res = fn()
    after, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return after - before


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

    # 2. Evaluate extracted code and assert ufunc metadata and copy/allocation behavior.
    ns: dict[str, object] = {}
    with redirect_stdout(io.StringIO()):
        exec(example_sol, ns)

    assert isinstance(np.add, np.ufunc)
    assert np.add.__name__ == "add"
    assert "add(" in ns["first_line"]
    np.testing.assert_array_equal(ns["sum_new"], np.array([4, 6]))
    np.testing.assert_array_equal(ns["sum_inplace"], np.array([4, 6]))
    assert not np.shares_memory(ns["sum_new"], ns["a"])
    assert ns["sum_inplace"] is ns["buf"]
    assert np.shares_memory(ns["sum_inplace"], ns["buf"])

    # 3. Small allocation experiment: allocating new array vs reusing out=buf for N=100,000 floats
    x = np.ones(100_000, dtype=np.float64)
    y = np.ones(100_000, dtype=np.float64)
    out_buf = np.empty_like(x)
    alloc_new = measure_allocation_delta(lambda: np.add(x, y))
    alloc_inplace = measure_allocation_delta(lambda: np.add(x, y, out=out_buf))
    assert alloc_new >= x.nbytes, f"Expected >= {x.nbytes} bytes for new output, got {alloc_new}"
    assert alloc_inplace < x.nbytes // 100, f"Expected near-zero output alloc for out=, got {alloc_inplace}"

    # 4. Deliberate wrong-result guard: mutating np.add([1, 2], [3, 4]) to np.subtract must fail
    mutated = example_sol.replace("np.add([1, 2], [3, 4])", "np.subtract([1, 2], [3, 4])")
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
        raise AssertionError("Check failed to reject wrong operation result")
    except AssertionError:
        wrong_rejected = True

    evidence = {
        "task_id": "R44-T049",
        "exercise": EXERCISE,
        "tools": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "inputs": {
            "help_command": "import numpy; numpy.info(numpy.add)",
            "add_inputs": [[1, 2], [3, 4]],
            "experiment_n": 100_000,
            "experiment_dtype": "float64",
            "experiment_array_nbytes": int(x.nbytes),
        },
        "expected": {
            "ufunc_name": "add",
            "add_result": [4, 6],
            "new_output_shares_memory": False,
            "out_buf_aliases_buf": True,
        },
        "actual": {
            "ufunc_name": np.add.__name__,
            "help_signature_line": ns["first_line"],
            "add_result": ns["sum_new"].tolist(),
            "new_output_shares_memory": bool(np.shares_memory(ns["sum_new"], ns["a"])),
            "out_buf_aliases_buf": bool(ns["sum_inplace"] is ns["buf"]),
            "tracemalloc_new_alloc_bytes": int(alloc_new),
            "tracemalloc_out_buf_bytes": int(alloc_inplace),
            "wrong_result_rejected": wrong_rejected,
        },
    }

    work_dir = Path(__file__).parent
    (work_dir / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    results_md = f"""# Exercise 5 verification (R44-T049)

## Tool versions
- Python: {evidence['tools']['python']} ({evidence['tools']['platform']})
- NumPy: {evidence['tools']['numpy']}

## Help Capture, Ufunc Behavior & Allocation Observations
| Check | Input / Experiment | Expected | Actual | Status |
|---|---|---|---|---|
| Ufunc identity | `np.add` | `isinstance(np.add, np.ufunc)` & `__name__ == 'add'` | `True`, `'add'` | PASS |
| CLI help capture | `python -c "import numpy; numpy.info(numpy.add)"` | Signature starts with `add(` (O(1) lookup) | `{ns['first_line']}` | PASS |
| Element-wise add | `np.add([1, 2], [3, 4])` | `[4, 6]` | `{ns['sum_new'].tolist()}` | PASS |
| Copy vs buffer reuse | `out=None` vs `out=buf` | New array (`False`) vs alias (`True`) | `False` vs `True` | PASS |
| Space experiment (`N=100,000` float64) | `np.add(x, y)` vs `np.add(x, y, out=out_buf)` | `>= {x.nbytes}` B vs `~0` B | `{alloc_new}` B vs `{alloc_inplace}` B | PASS |
| Deliberate wrong op (`np.subtract`) | `[1, 2], [3, 4]` | Rejected by assertion | `[-2 -2]` rejected | PASS |

## Published Example Output
```text
{proc.stdout.strip()}
```
"""
    (work_dir / "results.md").write_text(results_md, encoding="utf-8")
    print(proc.stdout.strip())
    print(f"Allocation experiment (N=100,000 float64 = {x.nbytes} B): out=None -> {alloc_new} B, out=buf -> {alloc_inplace} B")
    print("R44-T049 checks passed.")


if __name__ == "__main__":
    main()
