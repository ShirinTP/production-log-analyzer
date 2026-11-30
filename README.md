# Production Log Analyzer

A command-line Python application that validates structured log files and produces a summary of event counts, service activity, errors, and malformed lines.

**Roadmap project:** Engineer the Future — 1B.P
**Language:** Python 3
**Dependencies:** Python standard library only

## Features

- Reads log files as UTF-8, one line at a time.
- Validates timestamps, log levels, service names, and nonempty messages.
- Counts valid and invalid log entries.
- Reports counts for `INFO`, `WARN`, and `ERROR` events.
- Reports total events and error events per service.
- Identifies the service with the most errors; ties are resolved alphabetically.
- Records the original content and line number of malformed entries.
- Supports optional minimum-level filtering through the Python API.
- Reports command-line usage, missing files, non-file paths, decoding failures, and file-reading errors without displaying a traceback for those handled cases.

## Requirements

- Python 3.14 (tested)
- No third-party dependencies

## Project Structure

```text
03-production-log-analyzer/
├── log_analyzer.py
├── sample.log
├── README.md
├── evidence.md
├── notes.txt
├── run_all_tests.py
└── tests/
    ├── __init__.py
    ├── test_analyzer.py
    ├── test_cli.py
    ├── test_cli_errors.py
    ├── test_cli_final.py
    ├── test_edge_cases.py
    ├── test_file_errors.py
    ├── test_helper.py
    ├── test_integration.py
    ├── test_invalid_lines.py
    ├── test_level_filter.py
    └── test_top_error_service.py
```

The `__pycache__/` directory, when present, contains generated Python bytecode and should not be committed.

## How to Run

Open a terminal in the project directory and run:

```powershell
python log_analyzer.py sample.log
```

You can replace `sample.log` with the path to another log file:

```powershell
python log_analyzer.py path/to/your.log
```

The CLI accepts **exactly one positional argument** (the file path). It currently uses the default `INFO` minimum level; a command-line option for changing the filter is **not implemented**.

### Sample Output

Using the included `sample.log`:

```text
LOG ANALYZER
Valid Events: 10
Invalid Events: 2
INFO: 4
WARN: 2
ERROR: 4
Top Error Service: PAY
```

## Input Format

Each line must contain exactly four fields, separated by a vertical bar (`|`):

```text
YYYY-MM-DDTHH:MM:SS|LEVEL|SERVICE|MESSAGE
```

Example:

```text
2026-10-30T09:00:01|ERROR|PAY|timeout
```

### Validation Rules

| Field | Rule |
| --- | --- |
| Timestamp | Must represent a real date and time in the exact `YYYY-MM-DDTHH:MM:SS` format. |
| Level | Must be exactly `INFO`, `WARN`, or `ERROR` (uppercase). |
| Service | Must contain 2–6 uppercase ASCII letters (`A`–`Z`). |
| Message | Must contain at least one non-whitespace character after trimming. |
| Separators | Exactly three `|` separators, producing four fields. |

Leading and trailing whitespace around individual fields is removed before validation. A malformed line is counted as invalid and excluded from event statistics. Its line number and original content (without the trailing newline) are preserved in the Python API result.

## Python API

You can import the analyzer without triggering the command-line report:

```python
from log_analyzer import analyze_log

report = analyze_log("sample.log")
print(report["valid_count"])
print(report["top_error_service"])
```

To include only `WARN` and `ERROR` events:

```python
report = analyze_log("sample.log", min_level="WARN")
```

Supported minimum levels are `INFO`, `WARN`, and `ERROR`. The default is `INFO`. Invalid minimum levels raise `ValueError`.

Filtering occurs **after validation**. Events below the threshold are excluded from event statistics, but malformed lines remain in `invalid_count` and `invalid_lines`.

The returned dictionary contains six keys:

- `valid_count`: Number of valid events included after filtering.
- `invalid_count`: Number of malformed input lines.
- `levels`: Event counts for `INFO`, `WARN`, and `ERROR`.
- `services`: Per-service `total` and `errors` counts.
- `top_error_service`: Service with the most errors, or `None` if there are no errors.
- `invalid_lines`: List of objects containing `line_number` and `raw_line`.

## Command-Line Errors

| Situation | Standard error message | Exit code |
| --- | --- | ---: |
| Missing or extra command-line arguments | `Usage: python log_analyzer.py <path>` | 2 |
| File does not exist | `ERROR: File not found` | 1 |
| Path is not a regular file | `ERROR: Path is not a file` | 1 |
| File cannot be decoded as UTF-8 | `ERROR: Cannot decode file as UTF-8` | 1 |
| Other handled file-reading error | `ERROR: Cannot read file` | 1 |
| Successful analysis | Report printed to stdout | 0 |

For handled CLI errors, the program writes to stderr and does not print a report.

## Running Tests

From the project directory, run the existing regression suite:

```powershell
python run_all_tests.py
```

The runner executes **10 test suites** covering analysis, parsing edge cases, CLI behavior, invalid lines, error handling, integration, and filtering.

The standalone helper tests use Python's built-in `unittest` framework:

```powershell
python -m unittest tests.test_helper -v
```

These contain **5 additional test cases** for the extracted helper functions. They are not currently included in `run_all_tests.py`.

## Design Notes

- `analyze_log()` coordinates file reading, validation, filtering, and statistics collection.
- `parse_log_line()`, `validate_timestamp()`, and `validate_service()` handle input validation.
- `update_statistics()` updates counters for accepted events.
- `get_top_error_service()` selects the highest-error service with an alphabetical tie-break.
- `build_report()` creates the final results dictionary.
- Valid events are processed incrementally rather than retained in a list; details of malformed lines remain stored for reporting.

## Project Evidence

See [evidence.md](evidence.md) for the recorded test outcomes and implementation checkpoints.
