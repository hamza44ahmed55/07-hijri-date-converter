"""The question a person asks, and the doubt that comes with the answer."""

import datetime
import unittest

from hijri import calendar, convert


class DayTests(unittest.TestCase):
    def test_a_day_names_itself_in_both_calendars(self):
        day = convert.from_gregorian(2026, 12, 14).day
        self.assertEqual(day.gregorian, (2026, 12, 14))
        self.assertEqual(day.hijri, calendar.gregorian_to_islamic(2026, 12, 14))
        self.assertEqual(day.gregorian_text("en"), "14 December 2026")
        self.assertEqual(day.hijri_text("en"), "4 Rajab 1448")
        self.assertEqual(day.weekday_text("en"), "Monday")

    def test_shifting_a_day_moves_one_day(self):
        day = convert.from_gregorian(2026, 12, 14).day
        self.assertEqual(day.shift(1).gregorian, (2026, 12, 15))
        self.assertEqual(day.shift(-1).gregorian, (2026, 12, 13))
        self.assertEqual(day.shift(0), day)

    def test_a_shift_across_a_month_end_lands_on_the_right_day(self):
        day = convert.from_gregorian(2026, 12, 31).day
        self.assertEqual(day.shift(1).gregorian, (2027, 1, 1))
        self.assertEqual(day.shift(-31).gregorian, (2026, 11, 30))


class ConversionTests(unittest.TestCase):
    def test_the_answer_carries_the_day_before_and_after(self):
        conversion = convert.from_gregorian(2026, 12, 14)
        earlier, middle, later = conversion.candidates()
        self.assertEqual(middle, conversion.day)
        self.assertEqual(later.jdn - middle.jdn, 1)
        self.assertEqual(middle.jdn - earlier.jdn, 1)
        self.assertEqual(conversion.source, "gregorian")

    def test_a_hijri_date_converts_to_a_gregorian_one(self):
        conversion = convert.from_hijri(1448, 7, 4)
        self.assertEqual(conversion.day.gregorian, (2026, 12, 14))
        self.assertEqual(conversion.source, "hijri")

    def test_the_two_directions_agree(self):
        for year in (2024, 2025, 2026, 2027):
            for month in range(1, 13):
                forward = convert.from_gregorian(year, month, 1)
                back = convert.from_hijri(*forward.day.hijri)
                self.assertEqual(back.day.gregorian, (year, month, 1))

    def test_impossible_dates_are_refused_in_both_calendars(self):
        with self.assertRaises(ValueError):
            convert.from_gregorian(2026, 2, 30)
        with self.assertRaises(ValueError):
            convert.from_hijri(1448, 7, 31)

    def test_a_day_before_the_hijri_epoch_is_refused_at_the_door(self):
        # Not a lazy failure: the error names the reason the moment it is asked.
        with self.assertRaises(ValueError) as caught:
            convert.from_gregorian(600, 1, 1)
        self.assertIn("before the Hijri calendar began", str(caught.exception))

    def test_the_first_day_of_the_hijri_calendar_has_no_day_before_it(self):
        conversion = convert.from_hijri(1, 1, 1)
        self.assertEqual(conversion.day.gregorian, (622, 7, 19))
        self.assertTrue(conversion.day.in_hijri)
        self.assertFalse(conversion.earlier.in_hijri)
        self.assertEqual(conversion.day.weekday_text("en"), "Friday")

    def test_today_comes_from_the_clock_it_is_given(self):
        conversion = convert.today(datetime.date(2026, 12, 14))
        self.assertEqual(conversion.day.gregorian, (2026, 12, 14))


class MonthTests(unittest.TestCase):
    def test_a_gregorian_month_has_the_right_number_of_days(self):
        self.assertEqual(len(convert.gregorian_month_days(2026, 12)), 31)
        self.assertEqual(len(convert.gregorian_month_days(2024, 2)), 29)
        self.assertEqual(len(convert.gregorian_month_days(2026, 2)), 28)
        self.assertEqual(len(convert.gregorian_month_days(1900, 2)), 28)
        self.assertEqual(len(convert.gregorian_month_days(2000, 2)), 29)

    def test_a_hijri_month_has_twenty_nine_or_thirty_days(self):
        for year in range(1440, 1460):
            for month in range(1, 13):
                days = convert.hijri_month_days(year, month)
                self.assertIn(len(days), (29, 30))
                self.assertEqual(days[0].hijri, (year, month, 1))
                self.assertEqual(days[-1].hijri, (year, month, len(days)))

    def test_the_days_of_a_month_are_consecutive(self):
        days = convert.gregorian_month_days(2026, 12)
        for earlier, later in zip(days, days[1:]):
            self.assertEqual(later.jdn - earlier.jdn, 1)

    def test_a_month_before_the_epoch_is_refused_rather_than_half_named(self):
        with self.assertRaises(ValueError) as caught:
            convert.gregorian_month_days(600, 1)
        self.assertIn("before the Hijri calendar began", str(caught.exception))

    def test_a_month_that_does_not_exist_is_refused(self):
        with self.assertRaises(ValueError):
            convert.gregorian_month_days(2026, 13)
        with self.assertRaises(ValueError):
            convert.hijri_month_days(1448, 0)


class BetweenTests(unittest.TestCase):
    def test_the_difference_between_two_days_is_signed(self):
        start = convert.from_gregorian(2026, 1, 1).day
        end = convert.from_gregorian(2026, 12, 31).day
        self.assertEqual(convert.between(start, end), 364)
        self.assertEqual(convert.between(end, start), -364)


if __name__ == "__main__":
    unittest.main()
