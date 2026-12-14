"""Turning a conversion into the lines a person reads.

Every answer here says two things and admits a third: the Gregorian date, the
Hijri date the arithmetic calendar gives, and the fact that an announced
calendar may have begun the month a day either side. That admission is the
whole point, so it is never dropped from the output, whatever the language.
"""

from __future__ import annotations

from hijri import names
from hijri.convert import Conversion, Day

LABELS = {
    "ar": {
        "gregorian": "ميلادي",
        "hijri": "هجري",
        "weekday": "اليوم",
        "arithmetic": "الحساب الفلكي (التقويم الحسابي)",
        "announced": "التقويم المُعلن قد يختلف يومًا",
        "earlier": "اليوم السابق",
        "later": "اليوم التالي",
        "write": "اكتب على الورق",
        "check": "راجع الورقة: لو التقويم المعلن بدأ الشهر يومًا قبله أو بعده، التاريخ المكتوب هيختلف يوم واحد.",
        "days": "أيام",
        "between": "الفرق",
        "line": "سطر",
        "reason": "السبب",
        "text": "النص",
        "rows": "سطور",
        "read": "اتقرأ",
        "problems": "مش قابل للقراءة",
        "warnings": "تحذير",
        "wrote": "اتكتب",
        "month": "شهر",
        "count": "العدد",
        "date": "التاريخ",
        "before_epoch": "قبل بداية التقويم الهجري",
        "hijri_day": "يوم هجري",
        "hijri_month": "شهر هجري",
        "hijri_year": "سنة هجرية",
    },
    "en": {
        "gregorian": "Gregorian",
        "hijri": "Hijri",
        "weekday": "Weekday",
        "arithmetic": "arithmetic calendar",
        "announced": "an announced calendar may differ by a day",
        "earlier": "the day before",
        "later": "the day after",
        "write": "Write on the form",
        "check": "Check the paper: if the announced calendar began the month a day either side, the date written there differs by one day.",
        "days": "days",
        "between": "Difference",
        "line": "Line",
        "reason": "Reason",
        "text": "Text",
        "rows": "Rows",
        "read": "Read",
        "problems": "Unreadable",
        "warnings": "Warnings",
        "wrote": "Wrote",
        "month": "Month",
        "count": "Count",
        "date": "Date",
        "before_epoch": "before the Hijri calendar began",
        "hijri_day": "Hijri day",
        "hijri_month": "Hijri month",
        "hijri_year": "Hijri year",
    },
}


def label(lang: str, key: str) -> str:
    """The word for a key in that language."""
    return LABELS.get(lang, LABELS["ar"]).get(key, key)


def table(headers: list[str], rows: list[list[str]]) -> str:
    """A plain table that lines up in a terminal, whatever the script."""
    widths = [len(head) for head in headers]
    for row in rows:
        for index, cell in enumerate(row):
            if index < len(widths):
                widths[index] = max(widths[index], len(cell))
    lines = ["  ".join(head.ljust(widths[index]) for index, head in enumerate(headers)).rstrip()]
    lines.append("  ".join("-" * width for width in widths).rstrip())
    for row in rows:
        lines.append("  ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)).rstrip())
    return "\n".join(lines)


def hijri_name(day: Day, lang: str = "ar") -> str:
    """A day's Hijri date, or the plain reason it has none."""
    return day.hijri_text(lang) if day.in_hijri else label(lang, "before_epoch")


def conversion_text(conversion: Conversion, lang: str = "ar") -> str:
    """The block a person reads for one date: both calendars, and the doubt."""
    day = conversion.day
    lines = [
        f"{label(lang, 'gregorian')}: {day.gregorian_text(lang)}  ({names.iso(*day.gregorian)})",
        f"{label(lang, 'hijri')}: {day.hijri_text(lang)}",
        f"{label(lang, 'weekday')}: {day.weekday_text(lang)}",
        "",
        f"{label(lang, 'arithmetic')}: {names.iso(*day.hijri)}",
        f"{label(lang, 'earlier')}: {hijri_name(day.shift(-1), lang)}  ({names.iso(*day.shift(-1).gregorian)})",
        f"{label(lang, 'later')}: {hijri_name(day.shift(1), lang)}  ({names.iso(*day.shift(1).gregorian)})",
        label(lang, "check"),
    ]
    return "\n".join(lines)


def month_text(days: list[Day], lang: str = "ar") -> str:
    """A whole month, one line a day, both calendars on every line."""
    rows = [
        [
            names.digits(day.gregorian[2], lang),
            day.weekday_text(lang),
            names.digits(day.hijri[2], lang),
            names.hijri_month(day.hijri[1], lang),
            names.digits(day.hijri[0], lang),
        ]
        for day in days
    ]
    headers = [
        label(lang, "date"),
        label(lang, "weekday"),
        label(lang, "hijri_day"),
        label(lang, "hijri_month"),
        label(lang, "hijri_year"),
    ]
    return table(headers, rows)


def candidates_text(conversion: Conversion, lang: str = "ar") -> str:
    """The three days a clerk might write, side by side, for a form."""
    rows = [
        [label(lang, name), hijri_name(day, lang), names.iso(*day.gregorian)]
        for name, day in (("earlier", conversion.earlier),
                          ("arithmetic", conversion.day),
                          ("later", conversion.later))
    ]
    return table([label(lang, "write"), label(lang, "hijri"), label(lang, "gregorian")], rows)
