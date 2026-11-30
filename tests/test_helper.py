
import unittest
from collections import Counter

from log_analyzer import (
    update_statistics,
    get_top_error_service,
    build_report,
)


class TestStatisticsHelper(unittest.TestCase):

    def test_update_statistics(self):
        levels = Counter()
        services = Counter()
        errors = Counter()

        events = [
            {"level": "INFO", "service": "AUTH"},
            {"level": "WARN", "service": "AUTH"},
            {"level": "ERROR", "service": "PAY"},
            {"level": "ERROR", "service": "PAY"},
        ]

        for event in events:
            result = update_statistics(
                event, levels, services, errors
            )
            self.assertIsNone(result)

        self.assertEqual(
            levels,
            Counter({"INFO": 1, "WARN": 1, "ERROR": 2}),
        )
        self.assertEqual(
            services,
            Counter({"AUTH": 2, "PAY": 2}),
        )
        self.assertEqual(errors, Counter({"PAY": 2}))

    def test_top_error_service(self):
        cases = [
            ({}, None),
            ({"PAY": 3, "AUTH": 1}, "PAY"),
            ({"PAY": 2, "AUTH": 2}, "AUTH"),
            ({"SHIP": 1, "PAY": 1, "AUTH": 1}, "AUTH"),
        ]

        for counts, expected in cases:
            with self.subTest(counts=counts):
                original = counts.copy()
                self.assertEqual(
                    get_top_error_service(counts),
                    expected,
                )
                self.assertEqual(counts, original)

    def test_build_report(self):
        invalid = [
            {"line_number": 3, "raw_line": "bad line"}
        ]
        levels = Counter({"INFO": 1, "ERROR": 2})
        services = Counter({"AUTH": 1, "PAY": 2})
        errors = Counter({"PAY": 2})

        expected = {
            "valid_count": 3,
            "invalid_count": 1,
            "levels": {
                "INFO": 1,
                "WARN": 0,
                "ERROR": 2,
            },
            "services": {
                "AUTH": {"total": 1, "errors": 0},
                "PAY": {"total": 2, "errors": 2},
            },
            "top_error_service": "PAY",
            "invalid_lines": invalid,
        }

        self.assertEqual(
            build_report(invalid, levels, services, errors),
            expected,
        )

    def test_empty_report(self):
        expected = {
            "valid_count": 0,
            "invalid_count": 0,
            "levels": {
                "INFO": 0,
                "WARN": 0,
                "ERROR": 0,
            },
            "services": {},
            "top_error_service": None,
            "invalid_lines": [],
        }

        self.assertEqual(
            build_report([], Counter(), Counter(), Counter()),
            expected,
        )

    def test_report_preserves_inputs(self):
        invalid = [{"line_number": 2, "raw_line": "bad"}]
        levels = Counter({"WARN": 1})
        services = Counter({"AUTH": 1})
        errors = Counter()

        originals = (
            [item.copy() for item in invalid],
            levels.copy(),
            services.copy(),
            errors.copy(),
        )

        build_report(invalid, levels, services, errors)

        self.assertEqual(invalid, originals[0])
        self.assertEqual(levels, originals[1])
        self.assertEqual(services, originals[2])
        self.assertEqual(errors, originals[3])


if __name__ == "__main__":
    unittest.main(verbosity=2)
