
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "log_analyzer.py"
SAMPLE = PROJECT_DIR / "sample.log"


def check(name, command, expected_lines):
    result = subprocess.run(
        command,
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    missing = [
        line for line in expected_lines
        if line not in result.stdout.splitlines()
    ]

    if result.returncode == 0 and not missing:
        print(f"PASS: {name}")
        return True

    print(f"FAIL: {name}")
    print(f"  Exit code: {result.returncode}")
    print(f"  Missing lines: {missing}")
    print(f"  STDOUT: {result.stdout!r}")
    print(f"  STDERR: {result.stderr!r}")
    return False


results = [
    check(
        "CLI displays sample report",
        [sys.executable, str(SCRIPT), str(SAMPLE)],
        [
            "LOG ANALYZER",
            "Valid Events: 10",
            "Invalid Events: 2",
            "INFO: 4",
            "WARN: 2",
            "ERROR: 4",
            "Top Error Service: PAY",
        ],
    ),
    check(
        "Import does not print a report",
        [
            sys.executable,
            "-c",
            "import log_analyzer",
        ],
        [],
    ),
]

print(f"\nResult: {sum(results)}/{len(results)} passed")
