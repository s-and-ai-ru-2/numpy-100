import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 98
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


def build_fixture_code(example_code: str) -> str:
    """Substitute the (0,0)->(2,0)->(2,2) path and 5 equidistant samples into extracted code."""
    fixture = re.sub(
        r"(?ms)^phi\s*=.*?\ny\s*=[^\n]+$",
        "x = np.array([0., 2., 2.])\ny = np.array([0., 0., 2.])",
        example_code,
        count=1,
    )
    assert fixture != example_code, "Failed to substitute phi/x/y lines in extracted code"

    fixture_5 = re.sub(
        r"linspace\(\s*0\s*,\s*r\.max\(\)\s*,\s*200\s*\)",
        "linspace(0, r.max(), 5)",
        fixture,
        count=1,
    )
    assert fixture_5 != fixture, "Failed to substitute linspace(0, r.max(), 200) -> 5"
    return fixture_5


def run_and_capture(code: str) -> dict:
    script = (
        "import json as _json\n"
        "import numpy as np\n"
        + code
        + "\nprint('__CHECK_JSON__' + _json.dumps({\n"
        "    'dx': np.diff(x).tolist(),\n"
        "    'dy': np.diff(y).tolist(),\n"
        "    'dr': dr.tolist(),\n"
        "    'r': r.tolist(),\n"
        "    'r_max': float(r.max()),\n"
        "    'r_int': r_int.tolist(),\n"
        "    'x_int': x_int.tolist(),\n"
        "    'y_int': y_int.tolist(),\n"
        "}))\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("__CHECK_JSON__")]
    assert len(lines) == 1, f"Missing JSON marker in stdout: {proc.stdout!r}"
    return json.loads(lines[0][len("__CHECK_JSON__"):])


def main() -> None:
    ktx = parse_ktx(ROOT / "source" / "exercises100.ktx")
    example_sol = published_example(SOLUTION_FILES[0])
    example_hints = published_example(SOLUTION_FILES[1])
    assert example_sol == example_hints, "Solution markdown files disagree on published code"
    assert example_sol == ktx[f"a{EXERCISE}"], "Published code diverges from source/exercises100.ktx"

    hint_only = published_hint(HINT_FILES[0])
    hint_both = published_hint(HINT_FILES[1])
    assert hint_only == hint_both == ktx[f"h{EXERCISE}"], "Hints disagree with source/exercises100.ktx"

    # 1. Execute the extracted code with the (0,0)->(2,0)->(2,2) fixture and 5 samples.
    fixture_code = build_fixture_code(example_sol)
    fix = run_and_capture(fixture_code)

    assert np.allclose(fix["dx"], [2.0, 0.0]), f"Unexpected np.diff(x): {fix['dx']}"
    assert np.allclose(fix["dy"], [0.0, 2.0]), f"Unexpected np.diff(y): {fix['dy']}"
    assert np.allclose(fix["dr"], [2.0, 2.0]), f"Unexpected dr: {fix['dr']}"
    assert np.allclose(fix["r"], [0.0, 2.0, 4.0]), f"Unexpected r: {fix['r']}"
    assert np.allclose(fix["r_int"], [0.0, 1.0, 2.0, 3.0, 4.0]), f"Unexpected r_int: {fix['r_int']}"
    assert np.allclose(fix["x_int"], [0.0, 1.0, 2.0, 2.0, 2.0]), f"Unexpected x_int: {fix['x_int']}"
    assert np.allclose(fix["y_int"], [0.0, 0.0, 0.0, 1.0, 2.0]), f"Unexpected y_int: {fix['y_int']}"

    points = np.column_stack([fix["x_int"], fix["y_int"]])
    expected_points = np.array([[0.0, 0.0], [1.0, 0.0], [2.0, 0.0], [2.0, 1.0], [2.0, 2.0]])
    assert np.allclose(points, expected_points), f"Unexpected sampled points: {points.tolist()}"

    # 2. Execute the unmodified original example (200 samples).
    orig = run_and_capture(example_sol)
    assert len(orig["x_int"]) == 200, f"Expected 200 x_int samples, got {len(orig['x_int'])}"
    assert len(orig["y_int"]) == 200, f"Expected 200 y_int samples, got {len(orig['y_int'])}"
    assert np.isclose(orig["r_int"][0], 0.0), f"Expected r_int[0]==0, got {orig['r_int'][0]}"
    assert np.isclose(orig["r_int"][-1], orig["r_max"]), (
        f"Expected r_int[-1]==r.max() ({orig['r_max']}), got {orig['r_int'][-1]}"
    )

    print("fixture points:", [tuple(p) for p in points.tolist()])
    print(f"original 200-sample r_int[0]={orig['r_int'][0]} r_int[-1]={orig['r_int'][-1]:.6f}")
    print("R44-T037 check passed: fixture derivation and 200-sample example verified.")


if __name__ == "__main__":
    main()
