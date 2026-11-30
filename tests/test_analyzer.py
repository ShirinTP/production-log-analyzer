
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer import analyze_log


def event(level, service="PAY"):
    return f"2026-10-30T09:00:01|{level}|{service}|test"


def check(name, lines, expected):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "test.log"
        path.write_text("\n".join(lines), encoding="utf-8")

        try:
            actual = analyze_log(path)
        except Exception as exc:
            print(f"FAIL: {name}")
            print(f"  Exception: {type(exc).__name__}: {exc}")
            return False

    actual_subset = {
        key: actual.get(key)
        for key in expected
    }

    if actual_subset == expected:
        print(f"PASS: {name}")
        return True

    print(f"FAIL: {name}")
    print(f"  Expected: {expected}")
    print(f"  Actual:   {actual_subset}")
    return False


results = [
    check(
        "Empty file",
        [],
        {
            "valid_count": 0,
            "invalid_count": 0,
            "levels": {"INFO": 0, "WARN": 0, "ERROR": 0},
            "services": {},
        },
    ),
    check(
        "One service without errors",
        [event("INFO", "AUTH"), event("WARN", "AUTH")],
        {
            "valid_count": 2,
            "invalid_count": 0,
            "levels": {"INFO": 1, "WARN": 1, "ERROR": 0},
            "services": {
                "AUTH": {"total": 2, "errors": 0},
            },
        },
    ),
    check(
        "Multiple services",
        [
            event("ERROR", "PAY"),
            event("INFO", "AUTH"),
            event("ERROR", "PAY"),
            event("WARN", "SHIP"),
            event("ERROR", "SHIP"),
        ],
        {
            "valid_count": 5,
            "invalid_count": 0,
            "levels": {"INFO": 1, "WARN": 1, "ERROR": 3},
            "services": {
                "PAY": {"total": 2, "errors": 2},
                "AUTH": {"total": 1, "errors": 0},
                "SHIP": {"total": 2, "errors": 1},
            },
        },
    ),
    check(
        "Invalid events excluded",
        [
            event("ERROR", "PAY"),
            event("DEBUG", "PAY"),
            event("ERROR", "PAY_"),
            "bad line",
        ],
        {
            "valid_count": 1,
            "invalid_count": 3,
            "levels": {"INFO": 0, "WARN": 0, "ERROR": 1},
            "services": {
                "PAY": {"total": 1, "errors": 1},
            },
        },
    ),
    check(
        "Only ERROR events",
        [event("ERROR", "DB"), event("ERROR", "DB")],
        {
            "valid_count": 2,
            "invalid_count": 0,
            "levels": {"INFO": 0, "WARN": 0, "ERROR": 2},
            "services": {
                "DB": {"total": 2, "errors": 2},
            },
        },
    ),
]

print(f"\nResult: {sum(results)}/{len(results)} passed")
