
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer import analyze_log


def event(level, service="PAY"):
    return f"2026-10-30T09:00:01|{level}|{service}|test"


def check(name, lines, minimum, expected):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "test.log"
        path.write_text("\n".join(lines), encoding="utf-8")

        try:
            actual = analyze_log(path, min_level=minimum)
        except Exception as exc:
            print(f"FAIL: {name}")
            print(f"  Unexpected exception: {type(exc).__name__}: {exc}")
            return False

    passed = actual == expected
    print(f"{'PASS' if passed else 'FAIL'}: {name}")

    if not passed:
        print(f"  Expected: {expected!r}")
        print(f"  Actual:   {actual!r}")

    return passed


def report(valid, invalid, info, warn, error, services, top, invalid_lines=None):
    return {
        "valid_count": valid,
        "invalid_count": invalid,
        "levels": {
            "INFO": info,
            "WARN": warn,
            "ERROR": error,
        },
        "services": services,
        "top_error_service": top,
        "invalid_lines": invalid_lines if invalid_lines is not None else [],
    }


lines = [
    event("INFO", "AUTH"),
    event("WARN", "AUTH"),
    event("ERROR", "PAY"),
    event("ERROR", "PAY"),
    event("INFO", "SHIP"),
    "bad line",
]

results = [
    check(
        "INFO includes all levels",
        lines,
        "INFO",
        report(
            5, 1, 2, 1, 2,
            {
                "AUTH": {"total": 2, "errors": 0},
                "PAY": {"total": 2, "errors": 2},
                "SHIP": {"total": 1, "errors": 0},
            },
            "PAY",
            [{"line_number": 6, "raw_line": "bad line"}],
        ),
    ),
    check(
        "WARN excludes INFO",
        lines,
        "WARN",
        report(
            3, 1, 0, 1, 2,
            {
                "AUTH": {"total": 1, "errors": 0},
                "PAY": {"total": 2, "errors": 2},
            },
            "PAY",
            [{"line_number": 6, "raw_line": "bad line"}],
        ),
    ),
    check(
        "ERROR includes errors only",
        lines,
        "ERROR",
        report(
            2, 1, 0, 0, 2,
            {"PAY": {"total": 2, "errors": 2}},
            "PAY",
            [{"line_number": 6, "raw_line": "bad line"}],
        ),
    ),
    check(
        "No matching events",
        [event("INFO", "AUTH"), event("WARN", "PAY")],
        "ERROR",
        report(0, 0, 0, 0, 0, {}, None),
    ),
    check(
        "Invalid events remain invalid",
        [event("INFO"), "bad line", event("DEBUG")],
        "ERROR",
        report(
            0, 2, 0, 0, 0, {}, None,
            [
                {"line_number": 2, "raw_line": "bad line"},
                {"line_number": 3, "raw_line": event("DEBUG")},
            ],
        ),
    ),
]

with TemporaryDirectory() as directory:
    path = Path(directory) / "test.log"
    path.write_text(event("INFO") + "\n", encoding="utf-8")

    try:
        analyze_log(path, min_level="DEBUG")
    except ValueError:
        passed = True
    except Exception:
        passed = False
    else:
        passed = False

    results.append(passed)
    print(f"{'PASS' if passed else 'FAIL'}: Invalid filter rejected")

    try:
        original = analyze_log(path)
        explicit = analyze_log(path, min_level="INFO")
        passed = original == explicit
    except Exception:
        passed = False

    results.append(passed)
    print(f"{'PASS' if passed else 'FAIL'}: Default behavior preserved")

print(f"\nResult: {sum(results)}/{len(results)} passed")
