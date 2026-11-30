
from pathlib import Path

from log_analyzer import analyze_log


sample_path = Path(__file__).parent.parent / "sample.log"

expected = {
    "valid_count": 10,
    "invalid_count": 2,
    "levels": {
        "INFO": 4,
        "WARN": 2,
        "ERROR": 4,
    },
    "services": {
        "AUTH": {"total": 4, "errors": 1},
        "PAY": {"total": 3, "errors": 2},
        "SHIP": {"total": 3, "errors": 1},
    },
    "top_error_service": "PAY",
    "invalid_lines": [
        {"line_number": 6, "raw_line": "bad line"},
        {
            "line_number": 8,
            "raw_line": "2026-10-30T09:00:07|DEBUG|PAY|extra",
        },
    ],
}

try:
    actual = analyze_log(sample_path)
except Exception as exc:
    print(f"FAIL: Unexpected exception: {type(exc).__name__}: {exc}")
    raise SystemExit(1)

passed = True

for key, expected_value in expected.items():
    actual_value = actual.get(key)

    if actual_value == expected_value:
        print(f"PASS: {key}")
    else:
        passed = False
        print(f"FAIL: {key}")
        print(f"  Expected: {expected_value!r}")
        print(f"  Actual:   {actual_value!r}")

extra_keys = actual.keys() - expected.keys()

if extra_keys:
    passed = False
    print(f"FAIL: Unexpected output keys: {sorted(extra_keys)}")

print(f"\nIntegration result: {'PASS' if passed else 'FAIL'}")

if not passed:
    raise SystemExit(1)
