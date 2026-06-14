import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import date

from dateinfo.cli import format_table, main
from dateinfo.core import build_report


class RunMainMixin:
    def run_main(self, argv):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(argv)
        return code, buffer.getvalue()


class TableTest(unittest.TestCase):
    def test_header_and_row_count(self):
        table = format_table(build_report(date(2024, 2, 29), 2))
        lines = table.splitlines()
        self.assertIn("weekday", lines[0])
        self.assertEqual(len(lines), 4)

    def test_row_contents(self):
        table = format_table(build_report(date(2024, 2, 29), 1))
        self.assertIn("2024-02-29", table)
        self.assertIn("Thursday", table)
        self.assertIn("2024-W09", table)


class MainTest(RunMainMixin, unittest.TestCase):
    def test_table_is_default(self):
        code, output = self.run_main(["2024-02-29", "--range", "3"])
        self.assertEqual(code, 0)
        self.assertIn("2024-03-02", output)

    def test_json_output(self):
        code, output = self.run_main(["2024-02-29", "--range", "3", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(output)
        self.assertEqual(payload["summary"]["days"], 3)
        self.assertEqual(payload["days"][0]["weekday"], "Thursday")
        self.assertEqual(len(payload["days"]), 3)

    def test_weekends_only(self):
        code, output = self.run_main(["2024-02-29", "--range", "7", "--weekends-only"])
        self.assertEqual(code, 0)
        self.assertIn("Saturday", output)
        self.assertNotIn("Thursday", output)

    def test_weekends_only_without_weekend(self):
        code, _ = self.run_main(["2024-03-04", "--range", "2", "--weekends-only"])
        self.assertEqual(code, 1)
