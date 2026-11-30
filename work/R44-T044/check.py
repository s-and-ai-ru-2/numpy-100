#!/usr/bin/env python3
"""Check exercise 28 by executing its authoritative a28 source block."""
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
    if end < 0:
        end = len(text)
    return text[start:end].strip()


question = block("q28")
hint = block("h28")
article_code = block("a28")
assert "np.array(0) / np.array(0)" in question
assert "np.array(0) // np.array(0)" in question
assert "np.array([np.nan]).astype(int).astype(float)" in question
assert "np.isnan" in article_code and "np.isinf" in article_code
assert "np.errstate" in article_code

# Execute the exact published solution source, then assert its bindings and
# check six nearby zero-division cases (int/float, signed zeros, and arrays).
checks = r'''
import numpy as np
assert bool(np.isnan(division)) and not bool(np.isinf(division))
assert division_warnings == [{"category": "RuntimeWarning", "message": "invalid value encountered in divide"}]
assert int(floor_division) == 0
assert floor_division_warnings == [{"category": "RuntimeWarning", "message": "divide by zero encountered in floor_divide"}]
assert cast_result.dtype.kind == "f" and cast_result.shape == (1,)
assert np.isfinite(cast_result).all()
assert cast_warnings == [{"category": "RuntimeWarning", "message": "invalid value encountered in cast"}]

variation_inputs = [
    (np.array(0, dtype=np.int8), np.array(0, dtype=np.int8)),
    (np.array(0.0, dtype=np.float32), np.array(0.0, dtype=np.float32)),
    (np.array(0.0), np.array(-0.0)),
    (np.array(-0.0), np.array(0.0)),
    (np.zeros(3, dtype=np.int64), np.zeros(3, dtype=np.int64)),
    (np.zeros((2, 2)), np.zeros((2, 2))),
]
variation_results = []
for numerator, denominator in variation_inputs:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with np.errstate(divide="warn", invalid="warn"):
            true_result = np.divide(numerator, denominator)
            floor_result = np.floor_divide(numerator, denominator)
    assert np.isnan(true_result).all()
    assert not np.isinf(true_result).any()
    if np.issubdtype(numerator.dtype, np.integer):
        np.testing.assert_array_equal(floor_result, np.zeros_like(floor_result))
    else:
        assert np.isnan(floor_result).all()
    categories = [warning.category.__name__ for warning in caught]
    assert categories and all(category == "RuntimeWarning" for category in categories)
    variation_results.append({
        "numerator": numerator.tolist(),
        "denominator": denominator.tolist(),
        "true_division": np.asarray(true_result).tolist(),
        "true_division_is_nan": np.isnan(true_result).tolist(),
        "floor_division": np.asarray(floor_result).tolist(),
        "warning_categories": categories,
    })
def json_safe(value):
    if isinstance(value, float) and np.isnan(value):
        return "nan"
    if isinstance(value, float) and np.isinf(value):
        return "inf" if value > 0 else "-inf"
    if isinstance(value, list):
        return [json_safe(item) for item in value]
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    return value

print("CHECK_RESULTS=" + json.dumps(json_safe({
    "division": float(division) if not np.isnan(division) else "nan",
    "division_warning_categories": [w["category"] for w in division_warnings],
    "floor_division": int(floor_division),
    "floor_division_warning_categories": [w["category"] for w in floor_division_warnings],
    "cast_result": cast_result.tolist(),
    "cast_warning_categories": [w["category"] for w in cast_warnings],
    "variations": variation_results,
}), sort_keys=True, allow_nan=False))
'''

runtime_candidates = [sys.executable, shutil.which("python3"), "/private/tmp/numpy100-task-venv/bin/python"]
runtime = None
for candidate in runtime_candidates:
    if candidate and Path(candidate).exists():
        probe = subprocess.run(
            [candidate, "-c", "import numpy"],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if probe.returncode == 0:
            runtime = candidate
            break
if runtime is None:
    raise RuntimeError("No Python runtime with NumPy is available")

runtime_code = "import numpy as np, warnings, json\n" + article_code + "\n" + checks
try:
    proc = subprocess.run(
        [runtime, "-c", runtime_code],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
except subprocess.CalledProcessError as error:
    sys.stderr.write(error.stdout or "")
    sys.stderr.write(error.stderr or "")
    raise
lines = proc.stdout.splitlines()
result_line = next((line for line in lines if line.startswith("CHECK_RESULTS=")), None)
assert result_line is not None, proc.stdout
actual = json.loads(result_line.removeprefix("CHECK_RESULTS="))
expected = {
    "division": "nan",
    "division_warning_categories": ["RuntimeWarning"],
    "floor_division": 0,
    "floor_division_warning_categories": ["RuntimeWarning"],
    "cast_result": "one finite float; numeric value is NumPy-version/platform dependent",
    "cast_warning_categories": ["RuntimeWarning"],
    "bounded_variation_invariants": [
        "true division of zero by zero is nan",
        "integer floor division of zero by zero is zero",
        "floating floor division of zero by zero is nan",
        "all captured NumPy warnings are RuntimeWarning",
    ],
}
assert actual["division"] == expected["division"]
assert actual["division_warning_categories"] == expected["division_warning_categories"]
assert actual["floor_division"] == expected["floor_division"]
assert actual["floor_division_warning_categories"] == expected["floor_division_warning_categories"]
assert len(actual["cast_result"]) == 1 and actual["cast_result"][0] is not None
assert actual["cast_result"][0] == actual["cast_result"][0]  # finite, not nan
assert actual["cast_warning_categories"] == expected["cast_warning_categories"]
assert len(actual["variations"]) >= 5

# Confirm both generated solution pages display the same h28/a28 source and
# retain their Python code fences and surrounding numbered exercise heading.
for page in ("100_Numpy_exercises_with_solutions.md", "100_Numpy_exercises_with_hints_with_solutions.md"):
    rendered = (ROOT / page).read_text(encoding="utf-8")
    section = rendered.split("#### 28. ", 1)[1].split("#### 29. ", 1)[0]
    assert "```python" in section and "```" in section
    assert "division_is_nan" in section and "floor_division_warnings" in section
    assert question in section
    assert f"```python\n{article_code}\n```" in section
    if "with_hints" in page:
        assert "For this integer-scalar fixture" in section

versions = subprocess.run(
    [runtime, "-c", "import sys, numpy, importlib.metadata as m; print(sys.version.split()[0]); print(numpy.__version__); print(m.version('mdutils')); print(m.version('nbformat'))"],
    cwd=ROOT,
    text=True,
    capture_output=True,
    check=True,
).stdout.splitlines()
evidence = {
    "task": "R44-T044",
    "source_blocks": {"q28": question, "h28": hint, "a28": article_code},
    "inputs": {
        "fixture": "np.array(0)/np.array(0); np.array(0)//np.array(0); np.array([np.nan]).astype(int).astype(float)",
        "bounded_variations": [
            {"numerator": item["numerator"], "denominator": item["denominator"]}
            for item in actual["variations"]
        ],
    },
    "expected": expected,
    "actual": actual,
    "published_example_stdout": proc.stdout,
    "tool_versions": {
        "python": versions[0],
        "numpy": versions[1],
        "mdutils": versions[2],
        "nbformat": versions[3],
    },
}
(TASK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("Task R44-T044 checks passed: fixture plus six variations; generated pages match source.")
print(proc.stdout, end="")
