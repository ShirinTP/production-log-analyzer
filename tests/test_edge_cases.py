
from log_analyzer import parse_log_line


def check_valid(name, raw, expected):
    try:
        actual = parse_log_line(raw)
        passed = actual == expected
    except Exception as exc:
        passed = False
        print(f"  Unexpected exception: {exc}")

    print(f"{'PASS' if passed else 'FAIL'}: {name}")
    return passed


def check_invalid(name, raw):
    try:
        parse_log_line(raw)
    except ValueError:
        print(f"PASS: {name}")
        return True
    except Exception as exc:
        print(f"FAIL: {name} - {type(exc).__name__}")
        return False

    print(f"FAIL: {name} - Expected ValueError")
    return False


results = [
    check_valid(
        "Minimum service length",
        "2026-01-01T00:00:00|INFO|DB|ok",
        {
            "timestamp": "2026-01-01T00:00:00",
            "level": "INFO",
            "service": "DB",
            "message": "ok",
        },
    ),
    check_valid(
        "Maximum service length",
        "2026-12-31T23:59:59|WARN|ABCDEF|slow",
        {
            "timestamp": "2026-12-31T23:59:59",
            "level": "WARN",
            "service": "ABCDEF",
            "message": "slow",
        },
    ),
    check_valid(
        "Unicode message preserved",
        "2026-10-30T09:00:01|ERROR|PAY|خطای پرداخت",
        {
            "timestamp": "2026-10-30T09:00:01",
            "level": "ERROR",
            "service": "PAY",
            "message": "خطای پرداخت",
        },
    ),
    check_invalid(
        "Invalid leap day",
        "2025-02-29T09:00:01|INFO|DB|ok",
    ),
    check_valid(
        "Valid leap day",
        "2024-02-29T09:00:01|INFO|DB|ok",
        {
            "timestamp": "2024-02-29T09:00:01",
            "level": "INFO",
            "service": "DB",
            "message": "ok",
        },
    ),
    check_invalid(
        "Extra separator",
        "2026-10-30T09:00:01|ERROR|PAY|connection|timeout",
    ),
    check_invalid(
        "Non-English service character",
        "2026-10-30T09:00:01|ERROR|PÁY|timeout",
    ),
]

print(f"\nResult: {sum(results)}/{len(results)} passed")
