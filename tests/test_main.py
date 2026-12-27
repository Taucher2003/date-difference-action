#  Copyright 2026 Niklas van Schrick
#
#  Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
#
#  The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
#
#  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

from datetime import datetime

import pytest

import main

FINISHED = datetime(2021, 6, 4)
TODAY = datetime(2026, 12, 27)


class TestCalculateDays:
    def test_total_days_without_years_and_months(self):
        assert main.calculate_days(FINISHED, TODAY, False, False) == 2032

    def test_total_days_with_years_only(self):
        # Days forming the 5 full years are removed, the remaining
        # months stay part of the days: 2026-06-04 -> 2026-12-27.
        assert main.calculate_days(FINISHED, TODAY, True, False) == 206

    def test_total_days_with_months_only(self):
        # Days forming all 66 full months are removed: 23 remaining days.
        assert main.calculate_days(FINISHED, TODAY, False, True) == 23

    def test_total_days_with_years_and_months(self):
        assert main.calculate_days(FINISHED, TODAY, True, True) == 23

    def test_same_day(self):
        for years in (False, True):
            for months in (False, True):
                assert main.calculate_days(TODAY, TODAY, years, months) == 0

    def test_leap_day_start(self):
        start = datetime(2020, 2, 29)
        end = datetime(2024, 2, 29)
        assert main.calculate_days(start, end, False, False) == 1461
        assert main.calculate_days(start, end, True, False) == 0
        assert main.calculate_days(start, end, True, True) == 0

    def test_month_end_edge(self):
        # 2021-01-31 + one month is 2021-02-28, one day later is 2021-03-01.
        start = datetime(2021, 1, 31)
        end = datetime(2021, 3, 1)
        assert main.calculate_days(start, end, False, False) == 29
        assert main.calculate_days(start, end, False, True) == 1
        assert main.calculate_days(start, end, True, True) == 1

    def test_exact_full_years(self):
        start = datetime(2020, 6, 4)
        end = datetime(2026, 6, 4)
        assert main.calculate_days(start, end, True, False) == 0
        assert main.calculate_days(start, end, True, True) == 0


class TestCalculateMonths:
    def test_months_without_years(self):
        assert main.calculate_months(FINISHED, TODAY, False) == 66

    def test_months_with_years(self):
        assert main.calculate_months(FINISHED, TODAY, True) == 6

    def test_leap_day_start(self):
        start = datetime(2020, 2, 29)
        end = datetime(2024, 2, 29)
        assert main.calculate_months(start, end, False) == 48
        assert main.calculate_months(start, end, True) == 0


class TestCalculateYears:
    def test_years(self):
        assert main.calculate_years(FINISHED, TODAY) == 5

    def test_leap_day_start(self):
        assert main.calculate_years(datetime(2020, 2, 29), datetime(2024, 2, 29)) == 4


class TestGenerateReadmeContent:
    @pytest.fixture(autouse=True)
    def fixed_now(self, monkeypatch):
        class FixedDatetime(datetime):
            @classmethod
            def now(cls):
                return TODAY

        monkeypatch.setattr(main, "datetime", FixedDatetime)

    def test_years_and_days_are_updated(self):
        content = "Finished <!--timespan:start(%y years, %d days)(2021-06-04)-->5 years, 2032 days<!--timespan:end--> ago."
        expected = "Finished <!--timespan:start(%y years, %d days)(2021-06-04)-->5 years, 206 days<!--timespan:end--> ago."
        assert main.generate_readme_content(content) == expected

    def test_years_months_and_days_are_updated(self):
        content = "<!--timespan:start(%y years, %m months, %d days)(2021-06-04)-->5 years, 6 months, 23 days<!--timespan:end-->"
        assert main.generate_readme_content(content).endswith("5 years, 6 months, 23 days<!--timespan:end-->")

    def test_days_only_is_unchanged(self):
        content = "As example, this project has been finished <!--timespan:start(%d)(2021-06-04)-->2032<!--timespan:end--> days ago."
        assert main.generate_readme_content(content) == content

    def test_multiple_timespans_are_replaced(self):
        content = "A <!--timespan:start(%d)(2021-06-04)-->2032<!--timespan:end--> B <!--timespan:start(%y)(2020-06-04)-->6<!--timespan:end-->"
        result = main.generate_readme_content(content)
        assert result.startswith("A <!--timespan:start(%d)(2021-06-04)-->2032<!--timespan:end--> B ")
        assert "<!--timespan:start(%y)(2020-06-04)-->6<!--timespan:end-->" in result

    def test_env_date_is_resolved(self, monkeypatch):
        monkeypatch.setenv("1", "2021-06-04")
        content = "Finished <!--timespan:start(%y years, %d days)(env:1)-->5 years, 2032 days<!--timespan:end--> ago."
        expected = "Finished <!--timespan:start(%y years, %d days)(env:1)-->5 years, 206 days<!--timespan:end--> ago."
        assert main.generate_readme_content(content) == expected
