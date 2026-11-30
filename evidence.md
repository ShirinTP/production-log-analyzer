# Production Log Analyzer — Project Evidence

**Roadmap:** Engineer the Future — 1B.P
**Project:** Production Log Analyzer
**Status:** Implementation and refactoring completed; documentation and repository review in progress.

This file records development and verification evidence from actual test runs reported during the project. It is not a substitute for the executable test suite.

## 1. Implemented Functionality

- Strict parsing of four-field log entries.
- Real calendar date and timestamp-format validation.
- Validation of permitted log levels and ASCII uppercase service names.
- Counting valid and malformed input lines.
- Counting events by level and by service, including per-service error counts.
- Selecting the highest-error service with an alphabetical tie-break.
- Retaining malformed lines with their original line numbers.
- Command-line execution with defined error messages and exit codes.
- Optional minimum-level filtering through the Python function API.
- Refactoring into focused helper functions.
- Incremental processing of valid events without retaining all accepted records.

## 2. Representative Input and Output

Command:

```powershell
python log_analyzer.py sample.log
```

Expected report for the supplied sample data, verified during project development:

```text
LOG ANALYZER
Valid Events: 10
Invalid Events: 2
INFO: 4
WARN: 2
ERROR: 4
Top Error Service: PAY
```

The sample data includes 12 lines: 10 valid events and 2 malformed lines. The invalid entries include a line with the wrong number of fields and an event using an unsupported `DEBUG` level.

## 3. Verification Record

| Checkpoint | Reported result | What it verified |
| --- | --- | --- |
| CLI argument and path errors | 4/4 passed | Argument count, missing file, directory path, stderr, exit codes. |
| CLI final checks | 2/2 passed | Silent import and execution using an absolute path from another working directory. |
| Parsing edge cases | 7/7 passed | Service length boundaries, Persian text, leap dates, extra separators, and ASCII service restrictions. |
| File decoding/error tests | 3/3 passed | Valid UTF-8, invalid UTF-8 handled in CLI, and decoding errors propagated by the analyzer. |
| Minimum-level filtering | 7/7 passed | `INFO`, `WARN`, `ERROR` filters, empty matches, invalid-line preservation, invalid filter rejection, and default behavior. |
| Helper function unit tests | 5/5 passed | Counter updates, top error selection, report construction, empty report, and input preservation. |
| Full regression runner (before relocating tests) | 10/10 suites passed | Previously implemented functionality remained intact after refactoring. |
| Full regression runner (after relocating tests) | 10/10 suites passed | Test imports and file paths were repaired for the `tests/` directory. |

The full regression runner's `10/10` figure counts **test scripts**, not individual test cases. The helper test module was run separately and contains five test cases.

## 4. Regression Command

From the project root:

```powershell
python run_all_tests.py
```

Recorded successful summary:

```text
=== FINAL REGRESSION REPORT ===
Test suites passed: 10/10
REGRESSION RESULT: PASS
```

## 5. Helper Test Command

```powershell
python -m unittest tests.test_helper -v
```

The helper tests were previously run successfully using the original direct test-file command, with this reported summary:

```text
Ran 5 tests in 0.001s

OK
```

The exact runtime can vary. Run the command above again after any subsequent changes to record a fresh result.

## 6. Engineering Decisions

**Validate before filtering.** Invalid log lines are recorded even when the minimum level would otherwise exclude a valid event.

**Keep API and CLI responsibilities separate.** The analysis functions return structured data or propagate file errors; the CLI displays reports and user-facing errors.

**Use deterministic tie-breaking.** When multiple services have the same maximum number of errors, the alphabetically first service is selected.

**Process valid events incrementally.** Counters are updated while reading the file, avoiding a list of all accepted events. The `invalid_lines` list is intentionally retained because it is part of the output contract.

**Verify refactoring with regression tests.** Existing test suites were re-run after introducing filtering, extracting helper functions, and moving tests into a dedicated directory.

## Final Verification

- Regression tests: Passed
- Helper unit tests: Passed
- Documentation reviewed: Completed
- Repository structure reviewed: Completed
