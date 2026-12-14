"""What a person actually asks: this date in the other calendar, and how sure.

One conversion is not one date. The arithmetic calendar gives one answer; the
calendar a country announces can give the day before or the day after it. So
every answer here carries its neighbours, and paperwork is told to check the
printed day against them rather than trusting the computer blindly.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

from hijri import calendar, names


@dataclass(frozen=True)
class Day:
    """One day, named in both calendars."""

    jdn: int

    @property
    def gregorian(self) -> tuple[int, int, int]:
        """The Gregorian date of this day."""
        return calendar.jdn_to_gregorian(self.jdn)

    @property
    def hijri(self) -> tuple[int, int, int]:
        """The arithmetic Hijri date of this day."""
        return calendar.jdn_to_islamic(self.jdn)

    @property
    def weekday(self) -> int:
        """0 for Monday."""
        return calendar.weekday_index(self.jdn)

    @property
    def in_hijri(self) -> bool:
        """False for a day before the Hijri calendar began, which has no Hijri date."""
        return self.jdn >= calendar.ISLAMIC_EPOCH_JDN

    def gregorian_text(self, lang: str = "ar") -> str:
        """This day written the way a person writes a Gregorian date."""
        return names.gregorian_text(*self.gregorian, lang)

    def hijri_text(self, lang: str = "ar") -> str:
        """This day written the way a person writes a Hijri date."""
        return names.hijri_text(*self.hijri, lang)

    def weekday_text(self, lang: str = "ar") -> str:
        """The name of the weekday this day falls on."""
        return names.weekday(self.weekday, lang)

    def shift(self, days: int) -> "Day":
        """The day this many days later (or earlier, for a negative number)."""
        return Day(self.jdn + days)


@dataclass(frozen=True)
class Conversion:
    """A day, where it came from, and the days it could have been instead."""

    day: Day
    source: str  # "gregorian" or "hijri"

    @property
    def earlier(self) -> Day:
        """The day before this one."""
        return self.day.shift(-1)

    @property
    def later(self) -> Day:
        """The day after this one."""
        return self.day.shift(1)

    def candidates(self) -> tuple[Day, Day, Day]:
        """This day and its two neighbours.

        A country that began the month a day early prints, on this day, the
        Hijri date of the day after it; one that began a day late prints the
        date of the day before. So these three Hijri dates are the whole window
        a printed date can fall in, and the middle one is the arithmetic answer.
        """
        return (self.earlier, self.day, self.later)


def from_gregorian(year: int, month: int, day: int) -> Conversion:
    """Convert a Gregorian date. A day before the Hijri epoch has no answer."""
    if not calendar.is_valid_gregorian(year, month, day):
        raise ValueError(f"{year:04d}-{month:02d}-{day:02d} is not a real Gregorian date")
    jdn = calendar.gregorian_to_jdn(year, month, day)
    if jdn < calendar.ISLAMIC_EPOCH_JDN:
        raise ValueError(
            f"{year:04d}-{month:02d}-{day:02d} is before the Hijri calendar began "
            f"(19 July 622), so it has no Hijri date"
        )
    return Conversion(Day(jdn), "gregorian")


def from_hijri(year: int, month: int, day: int) -> Conversion:
    """Convert an arithmetic Hijri date."""
    if not calendar.is_valid_islamic(year, month, day):
        raise ValueError(
            f"{year}-{month}-{day} is not a real Hijri date on the arithmetic calendar"
        )
    return Conversion(Day(calendar.islamic_to_jdn(year, month, day)), "hijri")


def today(now: datetime.date | None = None) -> Conversion:
    """Today, taken from this machine's clock."""
    current = now or datetime.date.today()
    return from_gregorian(current.year, current.month, current.day)


def hijri_month_days(year: int, month: int) -> list[Day]:
    """Every day of a Hijri month, each named in both calendars."""
    if not 1 <= month <= 12:
        raise ValueError(f"month {month} is not a Hijri month (1 to 12)")
    length = calendar.month_length(year, month)
    first = calendar.islamic_to_jdn(year, month, 1)
    return [Day(first + offset) for offset in range(length)]


def gregorian_month_days(year: int, month: int) -> list[Day]:
    """Every day of a Gregorian month, each named in both calendars.

    A month that begins before the Hijri epoch is refused rather than returned
    half-named: every day in the list can be written in both calendars.
    """
    if not 1 <= year or not 1 <= month <= 12:
        raise ValueError(f"{year}-{month} is not a Gregorian month")
    first = calendar.gregorian_to_jdn(year, month, 1)
    if first < calendar.ISLAMIC_EPOCH_JDN:
        raise ValueError(f"{year}-{month:02d} is before the Hijri calendar began, so it has no Hijri dates")
    length = 28
    while calendar.is_valid_gregorian(year, month, length + 1):
        length += 1
    return [Day(first + offset) for offset in range(length)]


def between(start: Day, end: Day) -> int:
    """How many days apart two days are, signed."""
    return end.jdn - start.jdn
