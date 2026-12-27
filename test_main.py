import sys
import types
import unittest
from datetime import datetime
from unittest.mock import patch

if "github" not in sys.modules:
    try:
        import github  # noqa: F401
    except ModuleNotFoundError:
        stub_github = types.ModuleType("github")
        stub_github.Github = object
        stub_github.GithubException = Exception
        sys.modules["github"] = stub_github

import main


class TestCalculateDays(unittest.TestCase):
    def test_days_only(self):
        start = datetime(2021, 6, 4)
        end = datetime(2026, 12, 27, 12, 0)
        self.assertEqual(main.calculate_days(start, end, years=False, months=False), 2032)

    def test_years_only_subtracts_full_years(self):
        start = datetime(2021, 6, 4)
        end = datetime(2026, 12, 27, 12, 0)
        self.assertEqual(main.calculate_years(start, end), 5)
        self.assertEqual(main.calculate_days(start, end, years=True, months=False), 206)

    def test_months_only_subtracts_full_months(self):
        start = datetime(2021, 6, 4)
        end = datetime(2026, 12, 27, 12, 0)
        self.assertEqual(main.calculate_months(start, end, years=False), 66)
        self.assertEqual(main.calculate_days(start, end, years=False, months=True), 23)

    def test_years_and_months_subtracts_both(self):
        start = datetime(2021, 6, 4)
        end = datetime(2026, 12, 27, 12, 0)
        self.assertEqual(main.calculate_years(start, end), 5)
        self.assertEqual(main.calculate_months(start, end, years=True), 6)
        self.assertEqual(main.calculate_days(start, end, years=True, months=True), 23)

    def test_exact_year_boundary_and_day_before(self):
        start = datetime(2021, 6, 4)
        self.assertEqual(main.calculate_days(start, datetime(2026, 6, 4, 0, 0), years=True, months=False), 0)
        self.assertEqual(main.calculate_days(start, datetime(2026, 6, 4, 15, 30), years=True, months=False), 0)
        self.assertEqual(main.calculate_days(start, datetime(2026, 6, 3, 23, 59), years=True, months=False), 364)

    def test_leap_day_start(self):
        start = datetime(2020, 2, 29)
        self.assertEqual(main.calculate_days(start, datetime(2021, 2, 28, 12, 0), years=True, months=False), 0)
        self.assertEqual(main.calculate_days(start, datetime(2021, 3, 1, 12, 0), years=True, months=False), 1)
        self.assertEqual(main.calculate_days(start, datetime(2024, 2, 29, 0, 0), years=True, months=False), 0)

    def test_less_than_one_year(self):
        start = datetime(2026, 1, 1)
        end = datetime(2026, 6, 10, 8, 0)
        self.assertEqual(main.calculate_years(start, end), 0)
        self.assertEqual(main.calculate_days(start, end, years=True, months=False), 160)

    def test_future_date_with_years(self):
        start = datetime(2027, 1, 1)
        end = datetime(2025, 12, 27, 0, 0)
        self.assertEqual(main.calculate_years(start, end), -1)
        self.assertEqual(main.calculate_days(start, end, years=True, months=False), -5)

    def test_future_date_with_years_and_time_of_day(self):
        start = datetime(2027, 1, 1)
        end = datetime(2025, 12, 27, 12, 0)
        self.assertEqual(main.calculate_years(start, end), -1)
        self.assertEqual(main.calculate_days(start, end, years=True, months=False), -5)

    def test_generate_readme_content_formats(self):
        fixed_now = datetime(2026, 12, 27, 12, 0)

        class FixedDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return fixed_now

        content = (
            "<!--timespan:start(%d days)(2021-06-04)-->old<!--timespan:end-->\n"
            "<!--timespan:start(%y years, %d days)(2021-06-04)-->old<!--timespan:end-->\n"
            "<!--timespan:start(%m months, %d days)(2021-06-04)-->old<!--timespan:end-->\n"
            "<!--timespan:start(%y years, %m months, %d days)(2021-06-04)-->old<!--timespan:end-->"
        )
        expected = (
            "<!--timespan:start(%d days)(2021-06-04)-->2032 days<!--timespan:end-->\n"
            "<!--timespan:start(%y years, %d days)(2021-06-04)-->5 years, 206 days<!--timespan:end-->\n"
            "<!--timespan:start(%m months, %d days)(2021-06-04)-->66 months, 23 days<!--timespan:end-->\n"
            "<!--timespan:start(%y years, %m months, %d days)(2021-06-04)-->5 years, 6 months, 23 days<!--timespan:end-->"
        )
        with patch.object(main, "datetime", FixedDatetime):
            self.assertEqual(main.generate_readme_content(content), expected)


if __name__ == "__main__":
    unittest.main()
