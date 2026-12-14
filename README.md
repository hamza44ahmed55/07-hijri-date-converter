# محوّل التاريخ الهجري / Hijri date converter

Project 7 of 100. The idea: **modules**.

Live page: https://hamza44ahmed55.github.io/07-hijri-date-converter/ (the same converter in the
browser, in Arabic and English, for a phone).

A bank in Aswan prints the statement date in Hijri, the rent contract prints it in Gregorian, and
the ministry form asks for both on the same line. Converting by hand is arithmetic on a calendar
nobody carries in their head, and the month names do not line up: Rajab 1448 is not "July 2026",
it starts somewhere inside it.

**One idea: a date is a number of days, and the two calendars are two ways of naming that number,
so the whole program is one integer calculation with the words kept in a separate module.** It
would be used for real by anyone filling a form that asks for both dates, by a clerk reconciling a
bank statement printed in Hijri against a ledger kept in Gregorian, and by a small office that has
to put one date into a contract and the other into an invoice for the same day.

The tool never pretends to know which day a month began. It gives the arithmetic answer and the
day before and after it, because a country announces the start of the month by sighting and that
announcement can land a day either side of the arithmetic result.

## Nothing typed here leaves the device

Dates from a real form are personal: a birth date, a contract date, a statement date. The page
does all of its work in the browser and sends nothing anywhere, and the command line reads a local
file and writes a local file. Every example in this repo, in the tests and on the page is made up.

## What it does

- One date, either direction: both calendars, the weekday, and the two neighbouring days.
- A whole month: every day of a Gregorian month with its Hijri date beside it, or every day of a
  Hijri month with its Gregorian date, which is how a statement gets reconciled line by line.
- A file of dates: one date a line, converted together, with the lines that make no sense reported
  by line number instead of dropped.

## The modules, and why the split is there

The project teaches modules, so the boundaries are the lesson:

| Module | What it owns | What it must never know |
| --- | --- | --- |
| `hijri/calendar.py` | day arithmetic: Julian day numbers, leap years, month lengths | any word, any language, any output |
| `hijri/names.py` | month names, weekday names, Arabic-Indic digits | any arithmetic |
| `hijri/convert.py` | the question a person asks, and the doubt that comes with it | how it will be printed |
| `hijri/formatting.py` | the lines a person reads, in Arabic or English | how a date is computed |
| `hijri/batch.py` | a file of dates and the lines that fail | the command line |
| `hijri/cli.py` | arguments, exit codes, JSON | the calendar rules |

The test of a good boundary is that you can change one side without opening the other: adding a
third language touches `names.py` and `formatting.py` only, and replacing the arithmetic calendar
with an announced one touches `calendar.py` only, because everything above it asks for a Julian
day number and nothing else.

## Command line

```bash
python3 hijri_date.py convert 2026-12-14          # both calendars, Arabic, Arabic-Indic digits
python3 hijri_date.py convert 2026-12-14 --lang en
python3 hijri_date.py convert --hijri 1448-07-04  # the other way round
python3 hijri_date.py today
python3 hijri_date.py month 2026-12                  # every day, both calendars
python3 hijri_date.py batch --in dates.txt --out dates.csv
python3 hijri_date.py convert 2026-12-14 --json
```

Exit codes, because a script has to tell the difference: `0` every date converted, `1` the file was
read but some lines could not be, and they are reported, `2` nothing could be done (a date that is
not real, a month that does not exist, a file that is not there). An error is one line on stderr,
never a traceback.

A line of the input file may be `2026-12-14`, `14/12/2026`, `14.12.2026` or `2026/12/14`. A date
that reads both ways, like `03/04/2026`, is read day first, which is how it is written here, and
the row carries a warning saying so. A year below 1600 read as Gregorian carries a warning too,
because `1448-07-04` is both a real Gregorian day and how a Hijri date looks, and guessing would
be worse than saying.

## The page

`docs/index.html`, one file plus two scripts, no build step, no framework, no network. It shows
today in both calendars, converts a typed date either direction with the neighbouring days, and
draws a whole month as a grid with the other calendar in small print under each day. Arabic right
to left by default with Arabic-Indic digits, and an English toggle.

## What it does not do

- It does not know the announced calendar. It computes the arithmetic (tabular) one, and shows the
  two neighbouring days so a printed date can be matched against it. A country that began the
  month two days away from the arithmetic result would not be covered.
- It does not cover dates before the Hijri epoch (19 July 622). Asking for one is refused with that
  sentence rather than answered with a wrong number, and the first day of the Hijri calendar prints
  its own date with "before the Hijri calendar began" where the day before would go.
- It does not decide religious dates. Ramadan and Eid depend on the announcement, and the tool's
  job is to show the arithmetic date and the window, not to replace the announcement.

## Tests

```bash
python3 -m unittest discover -s tests -p 'test_*.py'   # 87 tests: calendar, convert, names, batch, command line
node tests/test_hijri_js.js                            # browser engine, 56 checks
python3 tests/generate_expected.py                     # rewrites tests/expected-conversions.json
```

The browser suite replays `tests/expected-conversions.json`, which the Python package generates, so
the page and the command line cannot disagree about a date without a test failing. The Python suite
round-trips every month boundary between 1900 and 2100 in both directions, checks that every day of
a ten-year stretch is exactly one day after the last, and keeps three anchor dates as a record of
where the arithmetic calendar lands, including one where it differs from the announced calendar by
a day, because that difference is the reason the tool shows its neighbours.

## Licence

MIT. See `LICENSE`.
