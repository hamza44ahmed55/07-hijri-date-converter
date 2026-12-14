"""The words for the numbers."""

import unittest

from hijri import names


class DigitTests(unittest.TestCase):
    def test_arabic_uses_arabic_indic_digits(self):
        self.assertEqual(names.digits(1448, "ar"), "١٤٤٨")
        self.assertEqual(names.digits(7, "ar"), "٧")

    def test_english_keeps_latin_digits(self):
        self.assertEqual(names.digits(1448, "en"), "1448")

    def test_iso_always_has_leading_zeros_and_latin_digits(self):
        self.assertEqual(names.iso(2026, 1, 4), "2026-01-04")
        self.assertEqual(names.iso(622, 7, 19), "0622-07-19")


class NameTests(unittest.TestCase):
    def test_twelve_hijri_months_in_both_languages(self):
        for lang in ("ar", "en"):
            month_names = [names.hijri_month(month, lang) for month in range(1, 13)]
            self.assertEqual(len(month_names), 12)
            self.assertEqual(len(set(month_names)), 12, f"a duplicate month name in {lang}")
            self.assertTrue(all(name.strip() for name in month_names))

    def test_twelve_gregorian_months_in_both_languages(self):
        for lang in ("ar", "en"):
            month_names = [names.gregorian_month(month, lang) for month in range(1, 13)]
            self.assertEqual(len(set(month_names)), 12)

    def test_seven_weekdays_in_both_languages(self):
        for lang in ("ar", "en"):
            days = [names.weekday(index, lang) for index in range(7)]
            self.assertEqual(len(set(days)), 7)

    def test_a_month_outside_the_year_is_refused(self):
        for month in (0, 13):
            with self.assertRaises(ValueError):
                names.hijri_month(month, "ar")
            with self.assertRaises(ValueError):
                names.gregorian_month(month, "en")

    def test_a_weekday_outside_the_week_is_refused(self):
        for index in (-1, 7):
            with self.assertRaises(ValueError):
                names.weekday(index, "ar")


class WritingTests(unittest.TestCase):
    def test_a_hijri_date_reads_the_way_a_clerk_writes_it(self):
        self.assertEqual(names.hijri_text(1448, 7, 4, "ar"), "٤ رجب ١٤٤٨")
        self.assertEqual(names.hijri_text(1448, 7, 4, "en"), "4 Rajab 1448")

    def test_a_gregorian_date_reads_the_way_a_form_prints_it(self):
        self.assertEqual(names.gregorian_text(2026, 12, 14, "ar"), "١٤ ديسمبر ٢٠٢٦")
        self.assertEqual(names.gregorian_text(2026, 12, 14, "en"), "14 December 2026")


if __name__ == "__main__":
    unittest.main()
