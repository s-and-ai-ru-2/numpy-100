#!/usr/bin/env python3
"""Verification checks for NumPy Exercise 4 (R44-T036)."""

from pathlib import Path
import re
import subprocess
import sys
import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[2]
KTX_PATH = REPO_ROOT / "source" / "exercises100.ktx"
MD_SOLUTIONS_PATH = REPO_ROOT / "100_Numpy_exercises_with_solutions.md"
MD_HINTS_SOLUTIONS_PATH = REPO_ROOT / "100_Numpy_exercises_with_hints_with_solutions.md"


def extract_ktx_block(ktx_path: Path, key: str) -> str:
    """Extract a keyed block (e.g. 'a4', 'h4', 'q4') from a .ktx file."""
    lines = ktx_path.read_text(encoding="utf-8").splitlines(keepends=True)
    current_key = ""
    buf = []
    blocks = {}
    for line in lines:
        if line.startswith("<"):
            if current_key:
                blocks[current_key] = "".join(buf).strip()
            current_key = line[1:].strip()
            buf = []
        else:
            buf.append(line)
    if current_key:
        blocks[current_key] = "".join(buf).strip()
    if key not in blocks:
        raise KeyError(f"Key '{key}' not found in {ktx_path}")
    return blocks[key]


def extract_md_a4_code(md_path: Path) -> str:
    """Extract the python fenced code block for exercise 4 from generated markdown."""
    content = md_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"#### 4\. .*?\n(?:`.*?`\s*\n)?\s*```python\n(.*?)\n```",
        re.DOTALL,
    )
    match = pattern.search(content)
    if not match:
        raise ValueError(f"Could not find Exercise 4 python code block in {md_path}")
    return match.group(1).strip()


def run_a4_example(code: str) -> list[str]:
    """Execute extracted Exercise 4 code in a python3 subprocess and return stdout lines."""
    script = code if "import numpy" in code else f"import numpy as np\n{code}\n"
    proc = subprocess.run(
        ["python3", "-c", script],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Subprocess failed with exit code {proc.returncode}:\n{proc.stderr}"
        )
    return proc.stdout.strip().splitlines()


def main() -> int:
    a4_code = extract_ktx_block(KTX_PATH, "a4")

    # Verify generated markdown files agree with authoritative source/exercises100.ktx
    for md_path in (MD_SOLUTIONS_PATH, MD_HINTS_SOLUTIONS_PATH):
        md_code = extract_md_a4_code(md_path)
        assert md_code == a4_code, (
            f"Generated markdown {md_path.name} is out of sync with source/exercises100.ktx"
        )

    # Execute extracted a4 code and check stdout
    lines = run_a4_example(a4_code)
    assert len(lines) == 2, f"Expected 2 output lines, got {len(lines)}: {lines!r}"
    assert lines[0] == "800 bytes", f"Line 1 mismatch: expected '800 bytes', got {lines[0]!r}"
    assert lines[1] == "800 bytes", f"Line 2 mismatch: expected '800 bytes', got {lines[1]!r}"

    # Verify original (10,10) float64 array intermediate values
    z_default = np.zeros((10, 10))
    assert z_default.dtype == np.float64, f"Expected float64, got {z_default.dtype}"
    assert z_default.size == 100, f"Expected size 100, got {z_default.size}"
    assert z_default.itemsize == 8, f"Expected itemsize 8, got {z_default.itemsize}"
    assert z_default.nbytes == 800, f"Expected nbytes 800, got {z_default.nbytes}"
    assert z_default.nbytes == z_default.size * z_default.itemsize

    # Verify (2,3) int16 concrete case
    z_int16 = np.zeros((2, 3), dtype=np.int16)
    assert z_int16.size == 6, f"Expected int16 size 6, got {z_int16.size}"
    assert z_int16.itemsize == 2, f"Expected int16 itemsize 2, got {z_int16.itemsize}"
    assert z_int16.nbytes == 12, f"Expected int16 nbytes 12, got {z_int16.nbytes}"
    assert z_int16.nbytes == z_int16.size * z_int16.itemsize

    # Verify (2,3) int64 concrete case and 4x comparison
    z_int64 = np.zeros((2, 3), dtype=np.int64)
    assert z_int64.size == 6, f"Expected int64 size 6, got {z_int64.size}"
    assert z_int64.itemsize == 8, f"Expected int64 itemsize 8, got {z_int64.itemsize}"
    assert z_int64.nbytes == 48, f"Expected int64 nbytes 48, got {z_int64.nbytes}"
    assert z_int64.nbytes == z_int64.size * z_int64.itemsize
    assert z_int64.nbytes == 4 * z_int16.nbytes, (
        f"Expected int64 nbytes ({z_int64.nbytes}) == 4 * int16 nbytes ({z_int16.nbytes})"
    )

    print("PASS: All Exercise 4 checks passed.")
    print(f"  a4 stdout: {lines}")
    print(f"  (10,10) float64: size={z_default.size}, itemsize={z_default.itemsize}, nbytes={z_default.nbytes}")
    print(f"  (2,3) int16:     size={z_int16.size}, itemsize={z_int16.itemsize}, nbytes={z_int16.nbytes}")
    print(f"  (2,3) int64:     size={z_int64.size}, itemsize={z_int64.itemsize}, nbytes={z_int64.nbytes}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
