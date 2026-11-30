
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer import analyze_log


def event(level, service):
    return f"2026-10-30T09:00:01|{level}|{service}|test"


def check(name, lines, expected_top):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "test.log"
        path.write_text("\n".join(lines), encoding="utf-8")

        try:
            result = analyze_log(path)
            actual_top = result["top_error_service"]
        except Exception as exc:
            print(f"FAIL: {name}")
            print(f"  Exception: {type(exc).__name__}: {exc}")
            return False

        if actual_top != expected_top:
            print(f"FAIL: {name}")
            print(f"  Expected: {expected_top!r}")
            print(f"  Actual:   {actual_top!r}")
            return False

        print(f"PASS: {name}")
        return True


results = [
    check(
        "Empty file",
        [],
        None,
    ),
    check(
        "No ERROR events",
        [event("INFO", "AUTH"), event("WARN", "PAY")],
        None,
    ),
    check(
        "One ERROR service",
        [event("ERROR", "PAY")],
        "PAY",
    ),
    check(
        "Most errors wins",
        [
            event("ERROR", "AUTH"),
            event("ERROR", "PAY"),
            event("ERROR", "PAY"),
            event("WARN", "AUTH"),
        ],
        "PAY",
    ),
    check(
        "Total events do not determine winner",
        [
            event("INFO", "AUTH"),
            event("INFO", "AUTH"),
            event("WARN", "AUTH"),
            event("ERROR", "PAY"),
        ],
        "PAY",
    ),
    check(
        "Alphabetical tie breaking",
        [
            event("ERROR", "PAY"),
            event("ERROR", "AUTH"),
            event("ERROR", "PAY"),
            event("ERROR", "AUTH"),
        ],
        "AUTH",
    ),
    check(
        "Invalid ERROR events excluded",
        [
            event("ERROR", "PAY"),
            event("ERROR", "PAY_"),
            event("ERROR", "AUTH"),
            event("DEBUG", "AUTH"),
        ],
        "AUTH",
    ),
    check(
        "Three-way alphabetical tie",
        [
            event("ERROR", "SHIP"),
            event("ERROR", "PAY"),
            event("ERROR", "AUTH"),
        ],
        "AUTH",
    ),
]

print(f"\nResult: {sum(results)}/{len(results)} passed")
