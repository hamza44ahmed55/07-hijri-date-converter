"""The command line: the words a person sees and the exit code a script reads."""

import contextlib
import io
import json
import os
import tempfile
import unittest

from hijri.cli import main


def run(*argv):
    """Run the command line and return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class ConvertTests(unittest.TestCase):
    def test_one_date_prints_both_calendars(self):
        code, out, err = run("convert", "2026-12-14", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Gregorian: 14 December 2026", out)
        self.assertIn("Hijri: 4 Rajab 1448", out)
        self.assertIn("Monday", out)

    def test_the_answer_always_names_the_two_neighbouring_days(self):
        code, out, _ = run("convert", "2026-12-14", "--lang", "en")
        self.assertIn("the day before", out)
        self.assertIn("the day after", out)
        self.assertIn("differs by one day", out)

    def test_arabic_is_the_default_and_uses_arabic_digits(self):
        code, out, _ = run("convert", "2026-12-14")
        self.assertIn("هجري", out)
        self.assertIn("٤ رجب ١٤٤٨", out)

    def test_several_dates_at_once(self):
        code, out, _ = run("convert", "2026-12-14", "2026-12-15", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertEqual(out.count("Gregorian:"), 2)

    def test_a_hijri_date_converts_the_other_way(self):
        code, out, _ = run("convert", "--hijri", "1448-07-04", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertIn("14 December 2026", out)

    def test_a_date_that_reads_both_ways_says_which_way_it_was_read(self):
        code, out, _ = run("convert", "03/04/2026", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertIn("Warnings", out)
        self.assertIn("day first", out)

    def test_the_json_carries_the_neighbours(self):
        code, out, _ = run("convert", "2026-12-14", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload[0]["gregorian"], "2026-12-14")
        self.assertEqual(payload[0]["hijri"], "1448-07-04")
        self.assertEqual(len(payload[0]["candidates"]), 3)
        self.assertEqual(payload[0]["candidates"][1]["gregorian"], "2026-12-14")
        self.assertEqual(payload[0]["warning"], "")

    def test_the_first_hijri_day_prints_without_a_day_before_it(self):
        code, out, err = run("convert", "--hijri", "1-1-1", "--lang", "en")
        self.assertEqual(code, 0, err)
        self.assertIn("1 Muharram 1", out)
        self.assertIn("before the Hijri calendar began", out)

    def test_the_json_leaves_the_missing_neighbour_empty_rather_than_guessing(self):
        code, out, _ = run("convert", "--hijri", "1-1-1", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertIsNone(payload[0]["candidates"][0]["hijri"])
        self.assertEqual(payload[0]["candidates"][1]["hijri"], "0001-01-01")

    def test_a_date_that_does_not_exist_is_one_line_and_exit_two(self):
        code, out, err = run("convert", "2026-02-30")
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("error:", err)
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertNotIn("Traceback", err)


class TodayTests(unittest.TestCase):
    def test_today_prints_both_calendars(self):
        code, out, _ = run("today", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertIn("Gregorian:", out)
        self.assertIn("Hijri:", out)


class MonthTests(unittest.TestCase):
    def test_a_gregorian_month_lists_every_day(self):
        code, out, _ = run("month", "2026-12", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 33)  # header, rule, 31 days

    def test_a_hijri_month_lists_twenty_nine_or_thirty_days(self):
        code, out, _ = run("month", "--hijri", "1448-07", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertIn(len(out.strip().splitlines()), (31, 32))

    def test_a_month_written_wrongly_is_refused(self):
        code, _, err = run("month", "December")
        self.assertEqual(code, 2)
        self.assertIn("2026-12", err)

    def test_a_month_that_does_not_exist_is_refused(self):
        code, _, err = run("month", "2026-13")
        self.assertEqual(code, 2)


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def write(self, name, body):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(body)
        return path

    def test_a_clean_file_exits_zero_and_writes_the_csv(self):
        source = self.write("dates.txt", "date\n2026-12-14\n2026-12-15\n")
        out_path = os.path.join(self.dir, "converted.csv")
        code, out, err = run("batch", "--in", source, "--out", out_path, "--lang", "en")
        self.assertEqual(code, 0, err)
        self.assertIn("Read: 2", out)
        self.assertTrue(os.path.exists(out_path))
        with open(out_path, encoding="utf-8") as handle:
            self.assertIn("2026-12-14,1448-07-04", handle.read())

    def test_an_unreadable_line_exits_one_and_names_its_line(self):
        source = self.write("dates.txt", "2026-12-14\nnot a date\n")
        code, out, _ = run("batch", "--in", source, "--lang", "en")
        self.assertEqual(code, 1)
        self.assertIn("Line", out)
        self.assertIn("2", out)
        self.assertIn("not a date", out)

    def test_the_json_says_what_could_not_be_read(self):
        source = self.write("dates.txt", "2026-12-14\n2026-02-30\n")
        code, out, _ = run("batch", "--in", source, "--json")
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertEqual(payload["rows"], 1)
        self.assertEqual(payload["problems"], 1)
        self.assertEqual(payload["unreadable"][0]["line"], 2)

    def test_a_missing_file_is_one_line_and_exit_two(self):
        code, out, err = run("batch", "--in", os.path.join(self.dir, "nope.txt"))
        self.assertEqual(code, 2)
        self.assertIn("cannot read", err)
        self.assertNotIn("Traceback", err)


class HelpTests(unittest.TestCase):
    def test_help_lists_the_commands(self):
        code, out, _ = run("--help")
        self.assertEqual(code, 0)
        for command in ("convert", "today", "month", "batch"):
            self.assertIn(command, out)

    def test_no_command_and_an_unknown_one_both_exit_two(self):
        self.assertEqual(run()[0], 2)
        code, _, err = run("convert-ish", "2026-12-14")
        self.assertEqual(code, 2)
        self.assertIn("unknown command", err)


if __name__ == "__main__":
    unittest.main()
