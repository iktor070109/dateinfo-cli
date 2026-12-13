import unittest
from datetime import date

from dateinfo.core import (
    DateInfoError,
    build_report,
    describe,
    parse_date,
    parse_range,
    summarize,
)


class ParseDateTest(unittest.TestCase):
    def test_iso_date(self):
        self.assertEqual(parse_date("2024-02-29"), date(2024, 2, 29))

    def test_extra_whitespace(self):
        self.assertEqual(parse_date("  2024-03-04 "), date(2024, 3, 4))

    def test_impossible_day(self):
        with self.assertRaises(DateInfoError):
            parse_date("2024-02-30")

    def test_free_text(self):
        with self.assertRaises(DateInfoError):
            parse_date("next tuesday")


class ParseRangeTest(unittest.TestCase):
    def test_plain_number(self):
        self.assertEqual(parse_range("7"), 7)

    def test_zero_is_rejected(self):
        with self.assertRaises(DateInfoError):
            parse_range("0")

    def test_too_long_is_rejected(self):
        with self.assertRaises(DateInfoError):
            parse_range("400")

    def test_words_are_rejected(self):
        with self.assertRaises(DateInfoError):
            parse_range("a week")


class DescribeTest(unittest.TestCase):
    def test_leap_day(self):
        info = describe(date(2024, 2, 29))
        self.assertEqual(info.weekday, "Thursday")
        self.assertEqual(info.iso_week, 9)
        self.assertEqual(info.label, "2024-W09")
        self.assertFalse(info.is_weekend)

    def test_saturday_is_weekend(self):
        self.assertTrue(describe(date(2024, 3, 2)).is_weekend)

    def test_iso_year_rollover(self):
        info = describe(date(2021, 1, 1))
        self.assertEqual(info.iso_year, 2020)
        self.assertEqual(info.iso_week, 53)


class ReportTest(unittest.TestCase):
    def test_length_and_order(self):
        report = build_report(date(2024, 2, 29), 7)
        self.assertEqual(len(report), 7)
        self.assertEqual(report[0].day, date(2024, 2, 29))
        self.assertEqual(report[-1].day, date(2024, 3, 6))

    def test_summary_counts_weekends(self):
        summary = summarize(build_report(date(2024, 2, 29), 7))
        self.assertEqual(summary["days"], 7)
        self.assertEqual(summary["weekend_days"], 2)
        self.assertEqual(summary["iso_weeks"], ["2024-W09", "2024-W10"])
        self.assertEqual(summary["start"], "2024-02-29")
        self.assertEqual(summary["end"], "2024-03-06")


class SummaryEdgeTest(unittest.TestCase):
    def test_full_week_has_two_weekend_days(self):
        summary = summarize(build_report(date(2024, 3, 4), 7))
        self.assertEqual(summary["weekend_days"], 2)

    def test_single_day_summary(self):
        summary = summarize(build_report(date(2024, 2, 29), 1))
        self.assertEqual(summary["iso_weeks"], ["2024-W09"])
        self.assertEqual(summary["start"], summary["end"])
