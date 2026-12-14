"""Reading a list of dates from a file, and reporting the ones that make no sense.

A file of dates is how this arrives in real life: a column exported from a
spreadsheet, one date a line. The rule is the same as anywhere else here: a
line that cannot be read is not skipped silently, it comes back with its line
number and the reason, so the person can fix the file instead of wondering
where a contract date went.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from hijri import convert, names

ISO_PATTERN = re.compile(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$")
HEADER_WORDS = {
    "date", "dates", "day", "the date", "tarikh", "التاريخ", "تاريخ", "تاريخ اليوم",
    "note", "notes", "description", "details", "amount", "value", "balance",
    "ملاحظات", "البيان", "التفاصيل", "المبلغ", "الرصيد",
}
DAY_FIRST_PATTERN = re.compile(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$")
HIJRI_PATTERN = re.compile(r"^(\d{1,4})[-/.](\d{1,2})[-/.](\d{1,2})$")


@dataclass(frozen=True)
class Row:
    """One line of the file that converted, with anything worth saying about it."""

    line_no: int
    source: str
    day: convert.Day
    warning: str = ""


@dataclass(frozen=True)
class Problem:
    """One line that could not be converted, and why, in the words of the file."""

    line_no: int
    reason: str
    text: str


@dataclass
class BatchResult:
    """Everything the batch found."""

    rows: list[Row] = field(default_factory=list)
    problems: list[Problem] = field(default_factory=list)
    hijri_input: bool = False

    def reasons(self) -> dict[str, int]:
        """How many lines failed for each reason, biggest first."""
        counts: dict[str, int] = {}
        for problem in self.problems:
            counts[problem.reason] = counts.get(problem.reason, 0) + 1
        return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def parse_line(text: str, hijri: bool = False) -> tuple[int, int, int, str]:
    """Read one date out of a line: (year, month, day, warning)."""
    value = " ".join(text.split())
    if not value:
        raise ValueError("empty")
    if hijri:
        match = HIJRI_PATTERN.match(value)
        if not match:
            raise ValueError("a Hijri date looks like 1448-07-04")
        return int(match.group(1)), int(match.group(2)), int(match.group(3)), ""
    match = ISO_PATTERN.match(value)
    if match:
        year, month, day = (int(part) for part in match.groups())
        if month > 12 and day <= 12:
            # 2026-14-12 can only be a month and a day written the other way round.
            month, day = day, month
            return year, month, day, "read as year-day-month"
        if year < 1600:
            # 1448-07-04 is a real Gregorian day in the year 1448, and it is also
            # how a Hijri date looks. Say which one was read instead of guessing.
            return year, month, day, f"read as a Gregorian year {year}; a Hijri date needs --hijri"
        return year, month, day, ""
    match = DAY_FIRST_PATTERN.match(value)
    if match:
        first, second, year = (int(part) for part in match.groups())
        if first > 12 and second > 12:
            raise ValueError(f"neither {first} nor {second} is a month")
        notes = []
        if first <= 12 and second <= 12:
            notes.append(f"read as day first: {first}/{second} could also be {second}/{first}")
        if year < 1600:
            notes.append(f"read as a Gregorian year {year}; a Hijri date needs --hijri")
        month, day = (second, first) if first > 12 or second <= 12 else (first, second)
        return year, month, day, "; ".join(notes)
    if re.match(r"^\d{1,3}[-/.]\d{1,2}[-/.]\d{1,2}$", value):
        raise ValueError(
            "a three-digit year: if that is a Hijri year, add --hijri; "
            "a Gregorian year is written in four digits"
        )
    raise ValueError("a date looks like 2026-12-14 or 14/12/2026")


def is_header(line: str) -> bool:
    """True when the first line names the column instead of holding a date.

    Only words that really are column names count. Anything else is kept, so a
    line that makes no sense is reported by number rather than quietly treated
    as a header and dropped.
    """
    cells = [cell.strip().lower() for cell in re.split(r"[,;\t]", line) if cell.strip()]
    return bool(cells) and all(cell in HEADER_WORDS for cell in cells)


def read_lines(text: str) -> list[tuple[int, str]]:
    """The lines worth reading: blanks dropped, a real header row dropped."""
    lines: list[tuple[int, str]] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        lines.append((number, stripped))
    if lines and is_header(lines[0][1]):
        lines = lines[1:]
    return lines


def convert_text(text: str, hijri: bool = False) -> BatchResult:
    """Convert every date in a block of text."""
    result = BatchResult(hijri_input=hijri)
    for line_no, value in read_lines(text):
        try:
            year, month, day, warning = parse_line(value, hijri=hijri)
            conversion = convert.from_hijri(year, month, day) if hijri else convert.from_gregorian(year, month, day)
        except ValueError as error:
            result.problems.append(Problem(line_no, str(error), value))
            continue
        result.rows.append(Row(line_no, value, conversion.day, warning))
    return result


def convert_file(path: str, hijri: bool = False) -> BatchResult:
    """Convert every date in a file."""
    with open(path, "r", encoding="utf-8-sig") as handle:
        return convert_text(handle.read(), hijri=hijri)


def to_csv(result: BatchResult) -> str:
    """The converted rows as CSV, with both calendars and the warning kept."""
    lines = ["line,input,gregorian,hijri,weekday,warning"]
    for row in result.rows:
        lines.append(
            ",".join(
                [
                    str(row.line_no),
                    _cell(row.source),
                    names.iso(*row.day.gregorian),
                    names.iso(*row.day.hijri),
                    row.day.weekday_text("en"),
                    _cell(row.warning),
                ]
            )
        )
    return "\n".join(lines) + "\n"


FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _cell(value: str) -> str:
    """A CSV cell: quoted when it holds a comma or a quote, and never a formula.

    The only text that reaches this file comes from the imported lines, so it is
    treated the way any imported text is: a cell a spreadsheet would run is
    written as text instead. A date never starts with those characters, so this
    costs nothing on real input and closes the hole on a strange one.
    """
    text = str(value)
    if text and text.lstrip(" \ufeff").startswith(FORMULA_PREFIXES):
        text = "'" + text
    if any(char in text for char in ',"\n'):
        return '"' + text.replace('"', '""') + '"'
    return text
