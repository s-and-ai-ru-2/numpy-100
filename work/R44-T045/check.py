#!/usr/bin/env python3
"""Execute the authoritative exercise 59 solution and check stable ordering."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
TASK_DIR = Path(__file__).resolve().parent
SOURCE = ROOT / "source" / "exercises100.ktx"


def block(name):
    text = SOURCE.read_text(encoding="utf-8")
    marker = f"< {name}\n"
    start = text.index(marker) + len(marker)
    end = text.find("\n< ", start)
    return text[start:].strip() if end < 0 else text[start:end].strip()


question = block("q59")
hint = block("h59")
article_code = block("a59")
assert "np.random.randint" not in article_code
assert 'argsort(kind="stable")' in article_code
assert "How to sort an array by the nth column?" in question

checks = r'''
import numpy as np
expected = np.array([[3, 7], [1, 8], [2, 9]])
np.testing.assert_array_equal(Z, np.array([[2, 9], [1, 8], [3, 7]]))
np.testing.assert_array_equal(Z[order], expected)

# Equal keys retain their input order, including multiple ties at the boundary.
tie_fixtures = [
    np.array([[10, 2], [11, 1], [12, 2], [13, 1]]),
    np.array([[20, 5], [21, 5], [22, 5]]),
    np.array([[30, 0], [31, 3], [32, 3], [33, 1]]),
]
tie_results = []
for fixture in tie_fixtures:
    indices = np.argsort(fixture[:, 1], kind="stable")
    ordered = fixture[indices]
    np.testing.assert_array_equal(ordered[:, 1], np.sort(fixture[:, 1], kind="stable"))
    for value in np.unique(fixture[:, 1]):
        before = fixture[fixture[:, 1] == value, 0]
        after = ordered[ordered[:, 1] == value, 0]
        np.testing.assert_array_equal(after, before)
    tie_results.append({"input": fixture.tolist(), "output": ordered.tolist()})
print("CHECK_RESULTS=" + json.dumps({
    "fixture_input": Z.tolist(),
    "sorted_output": Z[order].tolist(),
    "tie_policy": "stable: equal keys retain input row order",
    "tie_variations": tie_results,
}, sort_keys=True))
'''

runtime_candidates = [sys.executable, shutil.which("python3"), "/private/tmp/numpy100-task-venv/bin/python"]
runtime = None
for candidate in runtime_candidates:
    if candidate and Path(candidate).exists():
        probe = subprocess.run([candidate, "-c", "import numpy"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if probe.returncode == 0:
            runtime = candidate
            break
if runtime is None:
    raise RuntimeError("No Python runtime with NumPy is available")

try:
    proc = subprocess.run(
        [runtime, "-c", "import numpy as np, json\n" + article_code + "\n" + checks],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
except subprocess.CalledProcessError as error:
    sys.stderr.write(error.stdout or "")
    sys.stderr.write(error.stderr or "")
    raise

result_line = next((line for line in proc.stdout.splitlines() if line.startswith("CHECK_RESULTS=")), None)
assert result_line is not None, proc.stdout
actual = json.loads(result_line.removeprefix("CHECK_RESULTS="))
expected = {
    "fixture_input": [[2, 9], [1, 8], [3, 7]],
    "sorted_output": [[3, 7], [1, 8], [2, 9]],
    "tie_policy": "stable: equal keys retain input row order",
}
for key, value in expected.items():
    assert actual[key] == value
assert len(actual["tie_variations"]) == 3

for page in ("100_Numpy_exercises_with_solutions.md", "100_Numpy_exercises_with_hints_with_solutions.md"):
    rendered = (ROOT / page).read_text(encoding="utf-8")
    section = rendered.split("#### 59. ", 1)[1].split("#### 60. ", 1)[0]
    assert question in section
    assert f"```python\n{article_code}\n```" in section
    assert "kind=\"stable\"" in section
    if "with_hints" in page:
        assert "Use `np.argsort" in section and "original order" in section

versions = subprocess.run(
    [runtime, "-c", "import sys, numpy, importlib.metadata as m; print(sys.version.split()[0]); print(numpy.__version__); print(m.version('mdutils')); print(m.version('nbformat'))"],
    cwd=ROOT, text=True, capture_output=True, check=True,
).stdout.splitlines()
evidence = {
    "task": "R44-T045",
    "source_blocks": {"q59": question, "h59": hint, "a59": article_code},
    "inputs": {"fixture": expected["fixture_input"], "tie_variations": [item["input"] for item in actual["tie_variations"]]},
    "expected": expected,
    "actual": actual,
    "published_example_stdout": proc.stdout,
    "tool_versions": {"python": versions[0], "numpy": versions[1], "mdutils": versions[2], "nbformat": versions[3]},
}
(TASK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("Task R44-T045 checks passed: exact fixture, stable tie ordering, generated pages.")
print(proc.stdout, end="")
