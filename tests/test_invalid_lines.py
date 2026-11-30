
from pathlib import Path
from tempfile import TemporaryDirectory

from log_analyzer import analyze_log


VALID = "2026-10-30T09:00:01|ERROR|PAY|timeout"


def check(name, content, expected):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "test.log"
        path.write_bytes(content.encode("utf-8"))

        try:
            result = analyze_log(path)
            actual = result["invalid_lines"]
        except Exception as exc:
            print(f"FAIL: {name}")
            print(f"  Exception: {type(exc).__name__}: {exc}")
            return False

    if actual == expected:
        print(f"PASS: {name}")
        return True

    print(f"FAIL: {name}")
    print(f"  Expected: {expected!r}")
    print(f"  Actual:   {actual!r}")
    return False


results = [
    check(
        "Empty file",
        "",
        [],
    ),
    check(
        "All valid",
        VALID + "\n",
        [],
    ),
    check(
        "Malformed line number",
        VALID + "\nbad line\n",
        [{"line_number": 2, "raw_line": "bad line"}],
    ),
    check(
        "Blank line preserved",
        VALID + "\n\n",
        [{"line_number": 2, "raw_line": ""}],
    ),
    check(
        "Leading and trailing spaces preserved",
        VALID + "\n  bad line  \n",
        [{"line_number": 2, "raw_line": "  bad line  "}],
    ),
    check(
        "Multiple invalid lines in order",
        "bad line\n" + VALID + "\nERROR|PAY\n",
        [
            {"line_number": 1, "raw_line": "bad line"},
            {"line_number": 3, "raw_line": "ERROR|PAY"},
        ],
    ),
    check(
        "Windows CRLF",
        VALID + "\r\nbad line\r\n",
        [{"line_number": 2, "raw_line": "bad line"}],
    ),
]

print(f"\nResult: {sum(results)}/{len(results)} passed")
