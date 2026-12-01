import json
from pathlib import Path
import platform
import re
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 62
SOLUTION_FILES = (
    "100_Numpy_exercises_with_solutions.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)
HINT_FILES = (
    "100_Numpy_exercises_with_hints.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)

EXPECTED_CONCRETE = np.array([[11, 12, 13], [21, 22, 23], [31, 32, 33]])
EXPECTED_ARANGE = np.array([[0, 1, 2], [1, 2, 3], [2, 3, 4]])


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


def run_code_and_parse_arrays(code: str) -> tuple[list[np.ndarray], str]:
    """Execute code in a subprocess and parse printed NumPy 2D arrays."""
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    arrays = re.findall(r"\[\[.*?\]\]", proc.stdout, flags=re.DOTALL)
    parsed: list[np.ndarray] = []
    for block in arrays:
        rows = [
            [int(tok) for tok in row.strip().strip("[]").split()]
            for row in block.strip().splitlines()
        ]
        parsed.append(np.array(rows))
    return parsed, proc.stdout.strip()


def verify_code(code: str) -> tuple[list[np.ndarray], str]:
    parsed, stdout = run_code_and_parse_arrays(code)
    assert len(parsed) == 2, f"Expected 2 printed arrays, got {len(parsed)}: {stdout!r}"
    np.testing.assert_array_equal(parsed[0], EXPECTED_CONCRETE)
    np.testing.assert_array_equal(parsed[1], EXPECTED_ARANGE)
    return parsed, stdout


def main() -> None:
    ktx = parse_ktx(ROOT / "source" / "exercises100.ktx")
    example_sol = published_example(SOLUTION_FILES[0])
    example_hints = published_example(SOLUTION_FILES[1])
    assert example_sol == example_hints, "Solution markdown files disagree on published code"
    assert example_sol == ktx[f"a{EXERCISE}"], "Published code diverges from source/exercises100.ktx"

    hint_only = published_hint(HINT_FILES[0])
    hint_both = published_hint(HINT_FILES[1])
    assert hint_only == hint_both == ktx[f"h{EXERCISE}"], "Hints disagree with source/exercises100.ktx"

    # Execute the actual extracted example in a subprocess
    parsed, stdout = verify_code(example_sol)

    # Verify intermediate state for the concrete (3,1) and (1,3) case
    A = np.array([[10], [20], [30]])
    B = np.array([[1, 2, 3]])
    assert A.shape == (3, 1)
    assert B.shape == (1, 3)
    it = np.nditer([A, B, None])
    assert it.operands[2].shape == (3, 3)
    first_x, first_y, first_z = next(iter(it))
    first_z[...] = first_x + first_y
    assert int(first_x) == 10 and int(first_y) == 1 and int(first_z) == 11

    print(stdout)
    print("R44-T040 check passed: extracted exercise 62 example matches expected results.")


if __name__ == "__main__":
    main()
