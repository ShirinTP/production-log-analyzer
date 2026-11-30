
import re
import subprocess
import sys
import os
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent

TEST_FILES = [
    "test_analyzer.py",
    "test_top_error_service.py",
    "test_invalid_lines.py",
    "test_integration.py",
    "test_cli.py",
    "test_cli_errors.py",
    "test_cli_final.py",
    "test_edge_cases.py",
    "test_file_errors.py",
    "test_level_filter.py",
]


def run_test(filename):
    path = PROJECT_DIR / "tests" / filename

    if not path.is_file():
        print(f"FAIL: {filename} (file missing)")
        return False

    env = os.environ.copy()

    env["PYTHONPATH"] = os.pathsep.join(
        filter(
            None,
            [
                str(PROJECT_DIR),
                env.get("PYTHONPATH"),
            ],
        )
    )

    result = subprocess.run(
        [sys.executable, str(path)],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )

    output = result.stdout

    if filename == "test_integration.py":
        passed = "Integration result: PASS" in output
    else:
        match = re.search(
            r"Result:\s*(\d+)/(\d+)\s+passed",
            output,
        )
        passed = (
            match is not None
            and int(match.group(1)) == int(match.group(2))
            and int(match.group(2)) > 0
        )

    passed = (
        passed
        and result.returncode == 0
        and "FAIL:" not in output
    )

    print(f"{'PASS' if passed else 'FAIL'}: {filename}")

    if not passed:
        print("--- STDOUT ---")
        print(result.stdout)
        print("--- STDERR ---")
        print(result.stderr)

    return passed


results = [run_test(filename) for filename in TEST_FILES]

print("\n=== FINAL REGRESSION REPORT ===")
print(f"Test suites passed: {sum(results)}/{len(results)}")

if all(results):
    print("REGRESSION RESULT: PASS")
else:
    print("REGRESSION RESULT: FAIL")
    sys.exit(1)
