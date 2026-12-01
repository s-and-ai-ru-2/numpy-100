import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXERCISE = 2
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


def main() -> None:
    ktx = parse_ktx(ROOT / "source" / "exercises100.ktx")
    example_sol = published_example(SOLUTION_FILES[0])
    example_hints = published_example(SOLUTION_FILES[1])
    assert example_sol == example_hints, "Solution markdown files disagree on published code"
    assert example_sol == ktx[f"a{EXERCISE}"], "Published code diverges from source/exercises100.ktx"

    hint_only = published_hint(HINT_FILES[0])
    hint_both = published_hint(HINT_FILES[1])
    assert hint_only == hint_both == ktx[f"h{EXERCISE}"], "Hints disagree with source/exercises100.ktx"

    # 1. Execute the extracted example in a subprocess (prepending import numpy as np if needed)
    runnable = example_sol if "import numpy" in example_sol else f"import numpy as np\n{example_sol}"
    proc = subprocess.run(
        [sys.executable, "-c", runnable],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    lines = proc.stdout.splitlines()
    assert len(lines) >= 2, (
        f"Expected version line plus nonempty configuration output, got {len(lines)} line(s): {lines!r}"
    )
    first_line = lines[0].strip()
    assert first_line == np.version.version, (
        f"First printed line {first_line!r} does not match np.version.version {np.version.version!r}"
    )
    config_text = "\n".join(lines[1:]).strip()
    assert config_text, "Expected nonempty configuration output after version line"

    # 2. Verify the documented limitation and source contract in a subprocess
    contract_probe = """
import contextlib, io, json, types, numpy as np
buf_default = io.StringIO()
with contextlib.redirect_stdout(buf_default):
    ret_default = np.show_config()

buf_print = io.StringIO()
with contextlib.redirect_stdout(buf_print):
    print(np.show_config())

buf_dicts = io.StringIO()
with contextlib.redirect_stdout(buf_dicts):
    ret_dicts = np.show_config(mode="dicts")

invalid_err = None
try:
    np.show_config(mode="invalid")
except Exception as exc:
    invalid_err = type(exc).__name__

print(json.dumps({
    "version_is_module": isinstance(np.version, types.ModuleType),
    "dunder_version_is_str": isinstance(np.__version__, str),
    "version_matches_module": np.__version__ == np.version.version,
    "default_ret_is_none": ret_default is None,
    "default_stdout_nonempty": bool(buf_default.getvalue().strip()),
    "print_show_config_last_line": buf_print.getvalue().splitlines()[-1],
    "dicts_ret_is_dict": isinstance(ret_dicts, dict),
    "dicts_stdout_len": len(buf_dicts.getvalue()),
    "invalid_mode_err": invalid_err,
}))
"""
    probe_proc = subprocess.run(
        [sys.executable, "-c", contract_probe],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    obs = json.loads(probe_proc.stdout.strip().splitlines()[-1])
    assert obs["version_is_module"], "np.version should be a module"
    assert obs["dunder_version_is_str"], "np.__version__ should be a str"
    assert obs["version_matches_module"], "np.__version__ should match np.version.version"
    assert obs["default_ret_is_none"], "np.show_config() must return None"
    assert obs["default_stdout_nonempty"], "np.show_config() must print nonempty stdout"
    assert obs["print_show_config_last_line"] == "None", (
        f"Expected print(np.show_config()) to end with 'None', got {obs['print_show_config_last_line']!r}"
    )
    assert obs["dicts_ret_is_dict"], "np.show_config(mode='dicts') must return a dict"
    assert obs["dicts_stdout_len"] == 0, "np.show_config(mode='dicts') must not print to stdout"
    assert obs["invalid_mode_err"] == "AttributeError", (
        f"Expected AttributeError for invalid mode, got {obs['invalid_mode_err']!r}"
    )

    print(f"version={first_line} config_lines={len(lines) - 1} default_ret=None dicts_ret=dict")
    print("R44-T038 check passed: extracted exercise 2 output and documented limitations verified.")


if __name__ == "__main__":
    main()
