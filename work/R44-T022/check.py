from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 1
SOLUTION_FILES = (
    "100_Numpy_exercises_with_solutions.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)
SETUP = ""
CHECKS = """
import numpy
assert np is numpy
np.testing.assert_array_equal(np.arange(3), [0, 1, 2])
np.testing.assert_equal(np.arange(0).size, 0)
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
    assert output.splitlines() == ["[0, 1, 2]", "[]"], output
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
