"""The day arithmetic: the part everything else stands on."""

import datetime
import unittest

from hijri import calendar


class EpochTests(unittest.TestCase):
    def test_the_epoch_is_the_day_the_hijri_calendar_starts(self):
        self.assertEqual(calendar.gregorian_to_jdn(622, 7, 19), calendar.ISLAMIC_EPOCH_JDN)
        self.assertEqual(calendar.islamic_to_jdn(1, 1, 1), calendar.ISLAMIC_EPOCH_JDN)
        self.assertEqual(calendar.jdn_to_gregorian(calendar.ISLAMIC_EPOCH_JDN), (622, 7, 19))

    def test_the_first_day_fell_on_a_friday(self):
        self.assertEqual(calendar.weekday_index(calendar.ISLAMIC_EPOCH_JDN), 4)


class LeapTests(unittest.TestCase):
    def test_the_leap_years_of_the_cycle_are_the_ones_the_rule_names(self):
        leaps = [year for year in range(1, 31) if calendar.is_leap(year)]
        self.assertEqual(leaps, [2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29])

    def test_eleven_leap_years_in_every_thirty(self):
        for start in range(1, 300, 30):
            self.assertEqual(sum(1 for year in range(start, start + 30) if calendar.is_leap(year)), 11)

    def test_a_year_is_354_or_355_days_and_matches_its_months(self):
        for year in range(1400, 1460):
            total = sum(calendar.month_length(year, month) for month in range(1, 13))
            self.assertEqual(total, calendar.year_length(year))
            self.assertEqual(calendar.year_length(year), 355 if calendar.is_leap(year) else 354)


class MonthTests(unittest.TestCase):
    def test_months_alternate_and_the_twelfth_follows_the_leap_rule(self):
        for month in range(1, 12):
            self.assertEqual(calendar.month_length(1447, month), 30 if month % 2 else 29)
        self.assertEqual(calendar.month_length(1447, 12), 30 if calendar.is_leap(1447) else 29)

    def test_a_month_that_does_not_exist_is_refused(self):
        for month in (0, 13, -1):
            with self.assertRaises(ValueError):
                calendar.month_length(1447, month)

    def test_days_before_month_adds_up(self):
        self.assertEqual(calendar.days_before_month(1447, 1), 0)
        self.assertEqual(calendar.days_before_month(1447, 2), 30)
        self.assertEqual(calendar.days_before_month(1447, 12),
                         sum(calendar.month_length(1447, month) for month in range(1, 12)))


class RoundTripTests(unittest.TestCase):
    def test_gregorian_to_hijri_and_back_over_two_centuries(self):
        for year in range(1900, 2101):
            for month in range(1, 13):
                for day in (1, 14, 28):
                    if not calendar.is_valid_gregorian(year, month, day):
                        continue
                    hijri = calendar.gregorian_to_islamic(year, month, day)
                    self.assertEqual(calendar.islamic_to_gregorian(*hijri), (year, month, day),
                                     f"{year}-{month}-{day} came back wrong")

    def test_hijri_to_gregorian_and_back_over_a_hundred_and_fifty_years(self):
        for year in range(1350, 1501):
            for month in range(1, 13):
                self.assertEqual(calendar.gregorian_to_islamic(*calendar.islamic_to_gregorian(year, month, 1)),
                                 (year, month, 1))

    def test_every_day_of_a_long_stretch_is_one_day_later_than_the_last(self):
        start = calendar.gregorian_to_jdn(2020, 1, 1)
        previous = calendar.jdn_to_islamic(start)
        for offset in range(1, 4000):
            today = calendar.jdn_to_islamic(start + offset)
            step = calendar.islamic_to_jdn(*today) - calendar.islamic_to_jdn(*previous)
            self.assertEqual(step, 1, f"day {offset} jumped")
            previous = today

    def test_the_weekday_agrees_with_python_for_modern_dates(self):
        for year in (1900, 2000, 2024, 2026):
            for month in range(1, 13):
                for day in (1, 15, 28):
                    self.assertEqual(calendar.weekday_index(calendar.gregorian_to_jdn(year, month, day)),
                                     datetime.date(year, month, day).weekday())


class AnchorTests(unittest.TestCase):
    """Days the arithmetic calendar lands on, kept as a record of behaviour.

    The first two agree with the announced calendar for those years, which is
    worth knowing: the arithmetic one is usually within a day, not always exact.
    """

    def test_ramadan_1445_began_on_11_march_2024(self):
        self.assertEqual(calendar.islamic_to_gregorian(1445, 9, 1), (2024, 3, 11))

    def test_ramadan_1446_began_on_1_march_2025(self):
        self.assertEqual(calendar.islamic_to_gregorian(1446, 9, 1), (2025, 3, 1))

    def test_muharram_1447_is_one_day_later_than_the_announced_calendar(self):
        # The announced calendar began 1447 on 26 June 2025; the arithmetic one
        # says 27 June. This is the whole reason the tool shows both neighbours.
        self.assertEqual(calendar.islamic_to_gregorian(1447, 1, 1), (2025, 6, 27))


class ValidityTests(unittest.TestCase):
    def test_impossible_dates_are_refused(self):
        for year, month, day in ((2026, 2, 30), (2026, 13, 1), (2026, 4, 31), (2026, 1, 0)):
            self.assertFalse(calendar.is_valid_gregorian(year, month, day))
        for year, month, day in ((1448, 7, 31), (1448, 13, 1), (0, 1, 1), (1448, 2, 30)):
            self.assertFalse(calendar.is_valid_islamic(year, month, day))

    def test_a_leap_day_exists_only_in_a_leap_year(self):
        self.assertTrue(calendar.is_valid_gregorian(2024, 2, 29))
        self.assertFalse(calendar.is_valid_gregorian(2026, 2, 29))
        self.assertFalse(calendar.is_valid_gregorian(1900, 2, 29))
        self.assertTrue(calendar.is_valid_gregorian(2000, 2, 29))

    def test_converting_an_impossible_date_raises(self):
        with self.assertRaises(ValueError):
            calendar.gregorian_to_islamic(2026, 2, 30)
        with self.assertRaises(ValueError):
            calendar.islamic_to_jdn(1448, 7, 31)


if __name__ == "__main__":
    unittest.main()
