
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "log_analyzer.py"
SAMPLE = PROJECT_DIR / "sample.log"


def run(command, cwd):
    return subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


results = []

# Test 1: Import must be silent.
result = run(
    [sys.executable, "-c", "import log_analyzer"],
    PROJECT_DIR,
)

passed = (
    result.returncode == 0
    and result.stdout == ""
    and result.stderr == ""
)
results.append(passed)
print(f"{'PASS' if passed else 'FAIL'}: Silent import")


# Test 2: Absolute path works from another directory.
with TemporaryDirectory() as directory:
    result = run(
        [sys.executable, str(SCRIPT), str(SAMPLE)],
        directory,
    )

    expected_lines = [
        "LOG ANALYZER",
        "Valid Events: 10",
        "Invalid Events: 2",
        "INFO: 4",
        "WARN: 2",
        "ERROR: 4",
        "Top Error Service: PAY",
    ]

    passed = (
        result.returncode == 0
        and result.stderr == ""
        and result.stdout.splitlines() == expected_lines
    )

    results.append(passed)
    print(f"{'PASS' if passed else 'FAIL'}: Independent working directory")

    if not passed:
        print(f"STDOUT: {result.stdout!r}")
        print(f"STDERR: {result.stderr!r}")
        print(f"Exit code: {result.returncode}")


print(f"\nResult: {sum(results)}/{len(results)} passed")
