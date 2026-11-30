from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 49
SOLUTION_FILES = (
    "100_Numpy_exercises_with_solutions.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)
SETUP = """
from unittest.mock import patch
import numpy as np

np.set_printoptions(threshold=5, edgeitems=1, precision=3, linewidth=44)
previous = np.get_printoptions()
"""
CHECKS = """
assert "..." in np.array2string(Z)
assert np.get_printoptions() == previous
np.testing.assert_array_equal(
    [int(token) for token in formatted[1:-1].split()], np.arange(100)
)
assert manual.split() == [str(value) for value in range(100)]
with patch.object(np, "array2string", side_effect=RuntimeError("format failed")):
    try:
        full_array_text(Z)
    except RuntimeError as error:
        assert str(error) == "format failed"
    else:
        raise AssertionError("formatting failure should propagate")
assert np.get_printoptions() == previous
"""


def published_example(filename):
    text = (ROOT / filename).read_text(encoding="utf-8")
    heading = re.compile(rf"(?m)^#### {EXERCISE}\. .+\n")
    match, = heading.finditer(text)
    section = re.split(r"(?m)^#### \d+\. ", text[match.end():], maxsplit=1)[0]
    code, = re.findall(r"(?ms)^\x60\x60\x60python\n(.*?)^\x60\x60\x60\s*$", section)
    return code


def main():
    example = published_example(SOLUTION_FILES[0])
    assert example == published_example(SOLUTION_FILES[1]), "solution pages disagree"
    result = subprocess.run(
        [sys.executable, "-c", "\n".join((SETUP, example, CHECKS))],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    output = result.stdout
    lines = output.splitlines()
    assert lines[-1] == "Same values: True", output
    array_text = " ".join(lines[:-1]).strip()
    assert array_text.startswith("[") and array_text.endswith("]"), output
    assert array_text[1:-1].split() == [str(value) for value in range(100)], output
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
