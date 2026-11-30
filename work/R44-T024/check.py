from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 76
SOLUTION_FILES = (
    "100_Numpy_exercises_with_solutions.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)
SETUP = ""
CHECKS = """
np.testing.assert_array_equal(windows, [[0, 1, 2], [1, 2, 3], [2, 3, 4]])
fixtures = [
    (a, width),
    (np.arange(4), 1),
    (np.arange(4), 4),
    (np.arange(7)[::2], 2),
    (np.arange(7)[::-1], 3),
    (np.array([42]), 1),
    (np.array([2, 2, 9, 2]), 3),
]
for values, window in fixtures:
    row_count = len(values) - window + 1
    expected = [values[i:i + window].tolist() for i in range(row_count)]
    for view in (rolling(values, window), sliding_window_view(values, window)):
        assert view.shape == (row_count, window)
        np.testing.assert_array_equal(view, expected)
        assert np.shares_memory(values, view)
        assert not view.flags.writeable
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
    assert output.splitlines() == [
        "[[0, 1, 2], [1, 2, 3], [2, 3, 4]]",
        "True",
    ], output
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
