import ast
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 97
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


def extract_einsum_calls(code: str) -> list[str]:
    """Extract all np.einsum(...) call expressions from the published code in source order."""
    tree = ast.parse(code)
    calls: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id == "np"
                and func.attr == "einsum"
            ):
                src = ast.get_source_segment(code, node)
                assert src is not None
                calls.append((node.lineno, node.col_offset, src))
    calls.sort()
    return [src for _, _, src in calls]


def build_fixed_input_runner(example_code: str) -> str:
    """Substitute A=[1,2], B=[3,4] for the random.uniform inputs and return JSON of extracted einsum calls."""
    substituted = re.sub(
        r"(?m)^A\s*=\s*np\.random\.uniform\([^\n]+\)$",
        "A = np.array([1, 2])",
        example_code,
    )
    substituted = re.sub(
        r"(?m)^B\s*=\s*np\.random\.uniform\([^\n]+\)$",
        "B = np.array([3, 4])",
        substituted,
    )
    assert substituted != example_code, "Failed to substitute A and B random.uniform inputs"

    einsum_exprs = extract_einsum_calls(substituted)
    assert len(einsum_exprs) == 8, f"Expected 8 np.einsum calls (4 primary + 4 experiment), got {len(einsum_exprs)}"

    capture_lines = [
        "import json as _json",
        "def _pack(v):",
        "    return {'value': v.tolist() if hasattr(v, 'tolist') else int(v), 'shape': list(np.shape(v)), 'type': type(v).__name__, 'base_is_none': getattr(v, 'base', None) is None, 'shares_A': bool(np.shares_memory(v, A)), 'shares_B': bool(np.shares_memory(v, B))}",
        "_results = [_pack(expr) for expr in [" + ", ".join(einsum_exprs) + "]]",
        "print('__CHECK_JSON__' + _json.dumps(_results))",
    ]
    return substituted + "\n" + "\n".join(capture_lines) + "\n"


def assert_group(results: list[dict], a: np.ndarray, b: np.ndarray, label: str) -> None:
    r_sum, r_mul, r_inner, r_outer = results

    # 1. sum(A) == 3 and equals np.sum(A)
    expected_sum = int(np.sum(a))
    assert expected_sum == 3
    assert r_sum["shape"] == [], f"{label} sum shape expected [], got {r_sum['shape']}"
    assert r_sum["value"] == expected_sum == 3, f"{label} sum mismatch: {r_sum['value']}"
    assert not r_sum["shares_A"]

    # 2. elementwise product == [3, 8] and equals A * B
    expected_mul = (a * b).tolist()
    assert expected_mul == [3, 8]
    assert r_mul["shape"] == [2], f"{label} mul shape expected [2], got {r_mul['shape']}"
    np.testing.assert_array_equal(r_mul["value"], expected_mul)
    np.testing.assert_array_equal(r_mul["value"], [3, 8])
    assert r_mul["base_is_none"] and not r_mul["shares_A"] and not r_mul["shares_B"]

    # 3. inner == 11 and equals np.inner(A, B)
    expected_inner = int(np.inner(a, b))
    assert expected_inner == 11
    assert r_inner["shape"] == [], f"{label} inner shape expected [], got {r_inner['shape']}"
    assert r_inner["value"] == expected_inner == 11, f"{label} inner mismatch: {r_inner['value']}"
    assert not r_inner["shares_A"] and not r_inner["shares_B"]

    # 4. outer == [[3, 4], [6, 8]] and equals np.outer(A, B)
    expected_outer = np.outer(a, b).tolist()
    assert expected_outer == [[3, 4], [6, 8]]
    assert r_outer["shape"] == [2, 2], f"{label} outer shape expected [2, 2], got {r_outer['shape']}"
    np.testing.assert_array_equal(r_outer["value"], expected_outer)
    np.testing.assert_array_equal(r_outer["value"], [[3, 4], [6, 8]])
    assert r_outer["base_is_none"] and not r_outer["shares_A"] and not r_outer["shares_B"]


def main() -> None:
    ktx = parse_ktx(ROOT / "source" / "exercises100.ktx")
    example_sol = published_example(SOLUTION_FILES[0])
    example_hints = published_example(SOLUTION_FILES[1])
    assert example_sol == example_hints, "Solution markdown files disagree on published code"
    assert example_sol == ktx[f"a{EXERCISE}"], "Published code diverges from source/exercises100.ktx"

    hint_only = published_hint(HINT_FILES[0])
    hint_both = published_hint(HINT_FILES[1])
    assert hint_only == hint_both == ktx[f"h{EXERCISE}"], "Hints disagree with source/exercises100.ktx"

    # 1. Execute the actual published example as-is in a subprocess and propagate failures.
    pub_proc = subprocess.run(
        [sys.executable, "-c", example_sol],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    # 2. Execute extracted einsum expressions with A=[1,2], B=[3,4] substituted for random.uniform.
    runner_script = build_fixed_input_runner(example_sol)
    sub_proc = subprocess.run(
        [sys.executable, "-c", runner_script],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    json_line = [ln for ln in sub_proc.stdout.splitlines() if ln.startswith("__CHECK_JSON__")]
    assert len(json_line) == 1, f"Missing JSON output marker in subprocess stdout:\n{sub_proc.stdout}"
    results = json.loads(json_line[0][len("__CHECK_JSON__"):])

    a = np.array([1, 2])
    b = np.array([3, 4])
    assert_group(results[:4], a, b, "substituted primary einsum")
    assert_group(results[4:], a, b, "concrete experiment einsum")

    print(pub_proc.stdout.strip())
    print("R44-T039 check passed: extracted exercise 97 einsum operations match expected results.")


if __name__ == "__main__":
    main()
