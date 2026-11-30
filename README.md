# Production Log Analyzer

A standalone Python command-line application for validating, processing, and analyzing structured service logs. It provides event statistics, identifies problematic services, and handles malformed input and file-related errors.

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library-green)
![Regression Tests](https://img.shields.io/badge/Regression%20Suites-10%2F10%20Passed-brightgreen)
![Unit Tests](https://img.shields.io/badge/Unit%20Tests-5%2F5%20Passed-brightgreen)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Overview

This project demonstrates practical software engineering skills in Python, including structured data processing, input validation, defensive programming, modular design, command-line interfaces, automated testing, and regression-driven refactoring.

Originally developed as part of the **Engineer the Future** software engineering roadmap, the project is now organized as a standalone portfolio repository.

## Features

- Processes UTF-8 log files incrementally, one line at a time.
- Validates timestamps, log levels, service names, and messages.
- Counts valid and malformed log entries.
- Reports event counts for `INFO`, `WARN`, and `ERROR`.
- Calculates total events and error counts per service.
- Identifies the service with the most errors using deterministic alphabetical tie-breaking.
- Preserves malformed entries and their original line numbers.
- Supports minimum-level filtering through the Python API.
- Separates analysis logic from command-line presentation.
- Handles invalid arguments, missing files, invalid paths, decoding failures, and file-reading errors.
- Includes automated regression, unit, integration, and edge-case tests.
- Requires no third-party dependencies.

## Technical Skills Demonstrated

| Area | Implementation |
| --- | --- |
| Python | Functions, collections, iteration, and standard library |
| Data Processing | Structured text parsing, validation, filtering, and aggregation |
| File Handling | UTF-8 decoding and incremental file processing |
| Error Handling | Exception handling, controlled failures, and exit codes |
| Software Design | Modular functions and separation of responsibilities |
| Testing | Unit, integration, regression, CLI, and boundary testing |
| Code Quality | Refactoring, deterministic behavior, and readable implementation |
| Version Control | Git, GitHub, and project-specific version history |

## Requirements

- Python 3.14 (tested)
- No third-party dependencies

## Project Structure

```text
production-log-analyzer/
├── .gitignore
├── README.md
├── evidence.md
├── log_analyzer.py
├── run_all_tests.py
├── LICENCE
├── sample.log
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

Generated Python bytecode, virtual environments, personal notes, and local configuration files are excluded through `.gitignore`.

## Getting Started

Open a terminal in the project directory.

Run the analyzer with the included sample file:

```bash
python log_analyzer.py sample.log
```

To analyze another log file:

```bash
python log_analyzer.py path/to/your.log
```

The CLI accepts exactly one positional argument: the log file path.

The default minimum log level is `INFO`. Changing the minimum level is currently supported through the Python API, not through command-line options.

### Sample Output

```text
LOG ANALYZER
Valid Events: 10
Invalid Events: 2
INFO: 4
WARN: 2
ERROR: 4
Top Error Service: PAY
```

The included sample contains synthetic log data for demonstration and testing purposes.

## Input Format

Each log entry must contain exactly four fields separated by a vertical bar:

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
| Timestamp | Must represent a valid date and time in the exact `YYYY-MM-DDTHH:MM:SS` format. |
| Level | Must be exactly `INFO`, `WARN`, or `ERROR`. |
| Service | Must contain 2–6 uppercase ASCII letters (`A`–`Z`). |
| Message | Must contain at least one non-whitespace character after trimming. |
| Separators | Exactly three vertical bars, producing four fields. |

Leading and trailing whitespace around individual fields is removed before validation.

Malformed entries are excluded from event statistics but retained in the analysis result with their original line numbers and content, excluding the trailing newline.

## Python API

The analyzer can be imported and used independently of its command-line interface.

```python
from log_analyzer import analyze_log

report = analyze_log("sample.log")

print(report["valid_count"])
print(report["top_error_service"])
```

### Minimum-Level Filtering

To include only `WARN` and `ERROR` events:

```python
report = analyze_log("sample.log", min_level="WARN")
```

Supported minimum levels:

- `INFO` — includes all supported levels.
- `WARN` — includes warnings and errors.
- `ERROR` — includes errors only.

The default minimum level is `INFO`.

Invalid minimum levels raise `ValueError`.

Filtering occurs after validation. Events below the selected threshold are excluded from event statistics, while malformed entries remain included in the invalid-entry report.

### Return Structure

The `analyze_log()` function returns a dictionary containing six keys:

| Key | Description |
| --- | --- |
| `valid_count` | Number of valid events included after filtering. |
| `invalid_count` | Number of malformed input lines. |
| `levels` | Event counts grouped by log level. |
| `services` | Total events and error counts for each service. |
| `top_error_service` | Service with the highest error count, or `None` when no errors exist. |
| `invalid_lines` | Malformed entries containing their original content and line numbers. |

## Command-Line Error Handling

The application handles common execution failures and returns meaningful exit codes.

| Situation | Standard Error Message | Exit Code |
| --- | --- | ---: |
| Missing or extra arguments | `Usage: python log_analyzer.py <path>` | 2 |
| Missing file | `ERROR: File not found` | 1 |
| Path is not a regular file | `ERROR: Path is not a file` | 1 |
| Invalid UTF-8 encoding | `ERROR: Cannot decode file as UTF-8` | 1 |
| Other handled file-reading errors | `ERROR: Cannot read file` | 1 |
| Successful execution | Report printed to stdout | 0 |

Handled CLI errors are written to standard error (`stderr`) without printing a normal analysis report or an unnecessary traceback.

The reusable Python API allows file-related exceptions to propagate to the caller.

## Testing and Verification

The project includes automated tests covering normal behavior, invalid input, boundary conditions, command-line execution, and regression scenarios.

### Regression Tests

Run the regression test runner:

```bash
python run_all_tests.py
```

Expected summary:

```text
=== FINAL REGRESSION REPORT ===
Test suites passed: 10/10
REGRESSION RESULT: PASS
```

The regression runner executes ten test suites covering:

- Log analysis and aggregation
- Highest-error service selection
- Malformed input handling
- Integration behavior
- Command-line execution
- Command-line error handling
- Import safety
- Boundary conditions
- UTF-8 decoding and file errors
- Minimum-level filtering

### Helper Unit Tests

The extracted helper functions are tested independently using Python's built-in `unittest` framework.

```bash
python -m unittest tests.test_helper -v
```

These five additional test cases are not included in the regression runner.

They verify:

- Statistics updates
- Highest-error service selection
- Report construction
- Empty-report behavior
- Preservation of input data

### Latest Verification Results

The following checks were successfully executed on November 30, 2026, after extracting the project into its standalone repository.

| Verification | Result |
| --- | --- |
| Regression test suites | 10/10 passed |
| Helper unit tests | 5/5 passed |
| Sample CLI execution | Passed |
| Standalone repository verification | Passed |

The regression count represents test suites, not individual test cases.

These results describe the recorded verification run. Run the test commands again after making changes.

## Architecture and Design

The implementation separates file processing, validation, statistics collection, report construction, and command-line presentation.

```text
Input Log File
       |
       v
File Reading
       |
       v
Parsing and Validation
       |
       +------> Malformed Entry Collection
       |
       v
Minimum-Level Filtering
       |
       v
Statistics Collection
       |
       v
Structured Report
       |
       v
CLI Presentation
```

### Main Functions

| Function | Responsibility |
| --- | --- |
| `analyze_log()` | Coordinates file processing, validation, filtering, and aggregation. |
| `parse_log_line()` | Parses and validates an individual log entry. |
| `validate_timestamp()` | Validates calendar dates and timestamp formatting. |
| `validate_service()` | Validates service identifiers. |
| `update_statistics()` | Updates event and service counters. |
| `get_top_error_service()` | Selects the service with the highest error count. |
| `build_report()` | Constructs the final structured analysis result. |

### Engineering Decisions

**Validation before filtering**

Malformed entries are detected regardless of the selected minimum log level.

**Incremental processing**

Valid events are processed one at a time rather than stored in a complete list. Malformed entries are retained because they are required by the reporting contract.

**Deterministic behavior**

When multiple services have the same maximum error count, the alphabetically first service is selected.

**Separation of responsibilities**

The analysis functions return structured data. The command-line interface is responsible for displaying results and handling user-facing failures.

**Import safety**

Importing the analyzer does not automatically execute the command-line application.

**Regression-driven refactoring**

Existing tests are used to verify that refactoring does not introduce unintended behavioral changes.

## Current Limitations

- Supports one fixed log format.
- Supports three predefined log levels.
- Accepts UTF-8 encoded input files.
- Minimum-level filtering is available through the Python API but not as a CLI option.
- Malformed entries are retained in memory, which may increase memory usage when processing files with many invalid records.
- Does not provide real-time monitoring, log rotation, or centralized log collection.

This project is an educational, standalone log analysis utility rather than a production monitoring platform.

## Potential Improvements

Future extensions may include:

- Configurable command-line options using `argparse`.
- JSON and CSV report exports.
- Structured application logging.
- Configurable log formats and filtering rules.
- Type annotations and static analysis.
- Expanded automated testing with `pytest`.
- Continuous integration using GitHub Actions.
- Performance benchmarking for large log files.

These are potential extensions, not currently implemented features.

## Development Practices

The project emphasizes:

- Explicit input validation.
- Clear function responsibilities.
- Controlled error handling.
- Deterministic results.
- Automated verification.
- Regression-safe refactoring.
- Reproducible execution.
- Version control and documentation.

## Project Evidence

See [evidence.md](evidence.md) for detailed implementation checkpoints, engineering decisions, and recorded verification results.

## Project Status

Core implementation, refactoring, documentation, and standalone verification are complete.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.