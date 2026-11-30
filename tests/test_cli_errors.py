
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "log_analyzer.py"
SAMPLE = PROJECT_DIR / "sample.log"


def check(name, arguments, expected_code, expected_message):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *arguments],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    passed = (
        result.returncode == expected_code
        and expected_message in result.stderr.splitlines()
        and result.stdout == ""
        and "Traceback" not in result.stderr
    )

    if passed:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name}")
        print(f"  Expected exit code: {expected_code}")
        print(f"  Actual exit code:   {result.returncode}")
        print(f"  Expected message:   {expected_message!r}")
        print(f"  STDOUT: {result.stdout!r}")
        print(f"  STDERR: {result.stderr!r}")

    return passed


with TemporaryDirectory() as directory:
    missing_file = str(Path(directory) / "missing.log")

    results = [
        check(
            "No arguments",
            [],
            2,
            "Usage: python log_analyzer.py <path>",
        ),
        check(
            "Too many arguments",
            [str(SAMPLE), str(SAMPLE)],
            2,
            "Usage: python log_analyzer.py <path>",
        ),
        check(
            "Missing file",
            [missing_file],
            1,
            "ERROR: File not found",
        ),
        check(
            "Directory instead of file",
            [directory],
            1,
            "ERROR: Path is not a file",
        ),
    ]

print(f"\nResult: {sum(results)}/{len(results)} passed")
