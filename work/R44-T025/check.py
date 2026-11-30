from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 51
SOLUTION_FILES = (
    "100_Numpy_exercises_with_solutions.md",
    "100_Numpy_exercises_with_hints_with_solutions.md",
)
SETUP = ""
CHECKS = """
assert restored.shape == (1,)
assert restored.dtype == records.dtype == record_dtype
assert restored.dtype.names == ("position", "color")
for group, names, expected_values in (
    ("position", ("x", "y"), (1.25, -2.5)),
    ("color", ("r", "g", "b"), (0.25, 0.5, 0.75)),
):
    assert restored.dtype[group].names == names
    for field, expected in zip(names, expected_values):
        assert restored.dtype[group][field] == np.dtype("float64")
        np.testing.assert_allclose(restored[group][field], [expected], rtol=0, atol=0)
np.testing.assert_array_equal(restored, records)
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
    assert output.strip() == "[((1.25, -2.5), (0.25, 0.5, 0.75))]", output
    print(output, end="")
    print("All checks passed.")


if __name__ == "__main__":
    main()
