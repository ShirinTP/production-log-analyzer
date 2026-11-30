
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer import analyze_log

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "log_analyzer.py"


def check_cli(name, path, expected_code, expected_stdout, expected_stderr):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    passed = (
        result.returncode == expected_code
        and result.stdout == expected_stdout
        and result.stderr == expected_stderr
    )

    print(f"{'PASS' if passed else 'FAIL'}: {name}")

    if not passed:
        print(f"  Exit code: {result.returncode}")
        print(f"  STDOUT: {result.stdout!r}")
        print(f"  STDERR: {result.stderr!r}")

    return passed


with TemporaryDirectory() as directory:
    root = Path(directory)

    valid_file = root / "valid.log"
    valid_file.write_text(
        "2026-10-30T09:00:01|INFO|AUTH|سلام\n",
        encoding="utf-8",
    )

    invalid_file = root / "invalid-encoding.log"
    invalid_file.write_bytes(b"\xff\xfe\xfa")

    expected_report = (
        "LOG ANALYZER\n"
        "Valid Events: 1\n"
        "Invalid Events: 0\n"
        "INFO: 1\n"
        "WARN: 0\n"
        "ERROR: 0\n"
        "Top Error Service: None\n"
    )

    results = [
        check_cli(
            "Valid UTF-8 file",
            valid_file,
            0,
            expected_report,
            "",
        ),
        check_cli(
            "Invalid UTF-8 handled by CLI",
            invalid_file,
            1,
            "",
            "ERROR: Cannot decode file as UTF-8\n",
        ),
    ]

    try:
        analyze_log(invalid_file)
    except UnicodeDecodeError:
        print("PASS: Analyzer propagates decoding error")
        results.append(True)
    except Exception as exc:
        print(f"FAIL: Unexpected exception: {type(exc).__name__}")
        results.append(False)
    else:
        print("FAIL: Expected UnicodeDecodeError")
        results.append(False)

print(f"\nResult: {sum(results)}/{len(results)} passed")
