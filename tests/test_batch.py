"""A file of dates, and the lines that make no sense."""

import os
import tempfile
import unittest

from hijri import batch


class ParseTests(unittest.TestCase):
    def test_an_iso_date_is_read_as_written(self):
        self.assertEqual(batch.parse_line("2026-12-14"), (2026, 12, 14, ""))

    def test_a_day_first_date_is_read_day_first_and_says_so_when_it_could_be_either(self):
        year, month, day, warning = batch.parse_line("14/12/2026")
        self.assertEqual((year, month, day), (2026, 12, 14))
        self.assertEqual(warning, "")

        year, month, day, warning = batch.parse_line("03/04/2026")
        self.assertEqual((year, month, day), (2026, 4, 3))
        self.assertIn("day first", warning)
        self.assertIn("could also be", warning)

    def test_a_day_first_date_in_a_low_year_says_which_year_was_read(self):
        year, month, day, warning = batch.parse_line("04/07/1448")
        self.assertEqual((year, month, day), (1448, 7, 4))
        self.assertIn("needs --hijri", warning)

    def test_a_date_with_a_month_above_twelve_can_only_be_day_first(self):
        self.assertEqual(batch.parse_line("25/12/2026")[:3], (2026, 12, 25))
        self.assertEqual(batch.parse_line("12/25/2026")[:3], (2026, 12, 25))

    def test_a_year_first_date_written_the_other_way_round_is_swapped(self):
        year, month, day, warning = batch.parse_line("2026-14-12")
        self.assertEqual((year, month, day), (2026, 12, 14))
        self.assertIn("year-day-month", warning)

    def test_two_numbers_above_twelve_are_refused(self):
        with self.assertRaises(ValueError):
            batch.parse_line("25/25/2026")

    def test_a_hijri_looking_date_read_as_gregorian_says_so(self):
        # 1448-07-04 is a real Gregorian day in the year 1448, so it is not an
        # error; it is a warning, because it is also how a Hijri date looks.
        year, month, day, warning = batch.parse_line("1448-07-04")
        self.assertEqual((year, month, day), (1448, 7, 4))
        self.assertIn("needs --hijri", warning)
        self.assertEqual(batch.parse_line("1448-07-04", hijri=True), (1448, 7, 4, ""))

    def test_words_are_refused_with_a_hint(self):
        with self.assertRaises(ValueError) as caught:
            batch.parse_line("next Tuesday")
        self.assertIn("2026-12-14", str(caught.exception))


class ReadLinesTests(unittest.TestCase):
    def test_blank_lines_are_dropped_and_line_numbers_kept(self):
        lines = batch.read_lines("2026-01-01\n\n2026-02-01\n")
        self.assertEqual(lines, [(1, "2026-01-01"), (3, "2026-02-01")])

    def test_a_header_row_is_dropped_when_it_really_names_the_column(self):
        self.assertEqual(batch.read_lines("date\n2026-01-01\n"), [(2, "2026-01-01")])
        self.assertEqual(batch.read_lines("التاريخ\n2026-01-01\n"), [(2, "2026-01-01")])
        self.assertEqual(batch.read_lines("Date,Note\n2026-01-01,x\n"), [(2, "2026-01-01,x")])

    def test_a_first_line_that_is_not_a_header_is_reported_not_dropped(self):
        # The whole point of the project: nothing disappears quietly.
        lines = batch.read_lines("total for the month\n2026-01-01\n")
        self.assertEqual(len(lines), 2)
        result = batch.convert_text("total for the month\n2026-01-01\n")
        self.assertEqual(result.problems[0].line_no, 1)
        self.assertEqual(result.problems[0].text, "total for the month")
        self.assertEqual(len(result.rows), 1)

    def test_a_first_line_that_holds_a_date_is_not_mistaken_for_a_header(self):
        lines = batch.read_lines("2026-01-01\n2026-02-01\n")
        self.assertEqual(len(lines), 2)


class ConvertTextTests(unittest.TestCase):
    def test_every_readable_line_is_converted(self):
        result = batch.convert_text("2026-12-14\n2026-12-15\n")
        self.assertEqual(len(result.rows), 2)
        self.assertEqual(result.problems, [])
        self.assertEqual(result.rows[0].day.gregorian, (2026, 12, 14))

    def test_an_unreadable_line_is_reported_with_its_line_number_and_text(self):
        result = batch.convert_text("2026-12-14\nnot a date\n2026-12-16\n")
        self.assertEqual(len(result.rows), 2)
        self.assertEqual(len(result.problems), 1)
        self.assertEqual(result.problems[0].line_no, 2)
        self.assertEqual(result.problems[0].text, "not a date")
        self.assertIn("looks like", result.problems[0].reason)

    def test_a_real_looking_date_that_does_not_exist_is_a_problem_not_a_crash(self):
        result = batch.convert_text("2026-02-30\n")
        self.assertEqual(result.rows, [])
        self.assertEqual(result.problems[0].line_no, 1)
        self.assertIn("not a real Gregorian date", result.problems[0].reason)

    def test_reasons_are_counted_biggest_first(self):
        result = batch.convert_text("x1\ny2\n2026-02-30\n")
        self.assertEqual(result.reasons(), {"2026-02-30 is not a real Gregorian date": 1,
                                            "a date looks like 2026-12-14 or 14/12/2026": 2})

    def test_hijri_input_converts_the_other_way(self):
        result = batch.convert_text("1448-07-04\n", hijri=True)
        self.assertEqual(result.rows[0].day.gregorian, (2026, 12, 14))
        self.assertTrue(result.hijri_input)


class CsvTests(unittest.TestCase):
    def test_the_csv_carries_both_calendars_and_the_warning(self):
        result = batch.convert_text("03/04/2026\n")
        text = batch.to_csv(result)
        header, row = text.strip().splitlines()
        self.assertEqual(header, "line,input,gregorian,hijri,weekday,warning")
        self.assertTrue(row.startswith("1,03/04/2026,2026-04-03,"))
        self.assertIn("Friday", row)

    def test_a_cell_with_a_comma_is_quoted(self):
        self.assertEqual(batch._cell("a,b"), '"a,b"')
        self.assertEqual(batch._cell('a"b'), '"a""b"')
        self.assertEqual(batch._cell("plain"), "plain")

    def test_a_cell_that_a_spreadsheet_would_run_is_written_as_text(self):
        self.assertEqual(batch._cell("=1+1"), "'=1+1")
        self.assertEqual(batch._cell("  @cmd"), "'  @cmd")
        self.assertEqual(batch._cell("-5"), "'-5")
        self.assertEqual(batch._cell("2026-12-14"), "2026-12-14")

    def test_the_warning_survives_into_the_csv(self):
        result = batch.convert_text("03/04/2026\n")
        row = batch.to_csv(result).strip().splitlines()[1]
        self.assertIn("read as day first", row)

    def test_a_file_is_read_with_the_byte_order_mark_removed(self):
        directory = tempfile.mkdtemp()
        path = os.path.join(directory, "dates.csv")
        with open(path, "w", encoding="utf-8-sig") as handle:
            handle.write("date\n2026-12-14\n")
        result = batch.convert_file(path)
        self.assertEqual(len(result.rows), 1)
        self.assertEqual(result.rows[0].source, "2026-12-14")


if __name__ == "__main__":
    unittest.main()
