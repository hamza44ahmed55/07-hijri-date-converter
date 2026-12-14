"""The arithmetic of both calendars, in whole days and nothing else.

Two calendars meet here. The Gregorian one is fixed by rule. The Hijri one is
not: the month begins when the new crescent is seen, and a country announces
that day. What this module computes is the arithmetic Hijri calendar, the
tabular one (30-year cycle, leap years 2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29),
which is what a computer can know without being told. An announced calendar can
differ from it by a day, occasionally two, so every conversion here is a
starting point to check against the paper, not a verdict.

Everything is an integer Julian day number. No floating point, no timezone, no
locale: a date is a count of days, and the two calendars are two ways of naming
that count.
"""

from __future__ import annotations

# 1 Muharram 1 AH, the civil epoch: 19 July 622 in the proleptic Gregorian
# calendar (16 July 622 in the Julian one that was in use at the time).
ISLAMIC_EPOCH_JDN = 1_948_440
LEAP_YEARS_IN_CYCLE = (2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29)
DAYS_IN_MONTH = (30, 29)  # odd months have 30 days, even ones 29, and the last one varies
MONTHS_IN_YEAR = 12


def gregorian_to_jdn(year: int, month: int, day: int) -> int:
    """The Julian day number of a Gregorian date (Fliegel and Van Flandern)."""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def jdn_to_gregorian(jdn: int) -> tuple[int, int, int]:
    """The Gregorian date of a Julian day number."""
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + m // 10
    return year, month, day


def is_valid_gregorian(year: int, month: int, day: int) -> bool:
    """True when the three numbers name a real day on the Gregorian calendar."""
    if not 1 <= month <= 12 or day < 1:
        return False
    if month == 2:
        leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
        return day <= (29 if leap else 28)
    return day <= (30 if month in (4, 6, 9, 11) else 31)


def is_leap(year: int) -> bool:
    """True for a leap year in the arithmetic Hijri calendar."""
    return (11 * year + 14) % 30 < 11


def month_length(year: int, month: int) -> int:
    """How many days this Hijri month has, by the arithmetic rule."""
    if not 1 <= month <= MONTHS_IN_YEAR:
        raise ValueError(f"month {month} is not a Hijri month (1 to 12)")
    if month == 12:
        return 30 if is_leap(year) else 29
    return DAYS_IN_MONTH[(month - 1) % 2]


def year_length(year: int) -> int:
    """Days in a Hijri year: 354, or 355 in a leap year."""
    return 355 if is_leap(year) else 354


def days_before_year(year: int) -> int:
    """Days from the epoch to the first day of this Hijri year."""
    return (year - 1) * 354 + (3 + 11 * year) // 30


def days_before_month(year: int, month: int) -> int:
    """Days from the start of the Hijri year to the first day of this month."""
    if not 1 <= month <= MONTHS_IN_YEAR:
        raise ValueError(f"month {month} is not a Hijri month (1 to 12)")
    days = 0
    for earlier in range(1, month):
        days += month_length(year, earlier)
    return days


def is_valid_islamic(year: int, month: int, day: int) -> bool:
    """True when the three numbers name a real day on the arithmetic Hijri calendar."""
    if year < 1 or not 1 <= month <= MONTHS_IN_YEAR or day < 1:
        return False
    return day <= month_length(year, month)


def islamic_to_jdn(year: int, month: int, day: int) -> int:
    """The Julian day number of a Hijri date on the arithmetic calendar."""
    if not is_valid_islamic(year, month, day):
        raise ValueError(f"{year}-{month}-{day} is not a day on the Hijri calendar")
    return ISLAMIC_EPOCH_JDN + days_before_year(year) + days_before_month(year, month) + day - 1


def jdn_to_islamic(jdn: int) -> tuple[int, int, int]:
    """The Hijri date, on the arithmetic calendar, of a Julian day number."""
    days = jdn - ISLAMIC_EPOCH_JDN
    if days < 0:
        raise ValueError("that day is before the Hijri epoch")
    # A close estimate first, then walk to the exact year: the estimate is never
    # more than one year out, so the walk is short.
    year = max(1, (30 * days + 10646) // 10631)
    while year > 1 and days < days_before_year(year):
        year -= 1
    while days >= days_before_year(year + 1):
        year += 1
    remaining = days - days_before_year(year)
    month = 1
    while remaining >= month_length(year, month):
        remaining -= month_length(year, month)
        month += 1
    return year, month, remaining + 1


def gregorian_to_islamic(year: int, month: int, day: int) -> tuple[int, int, int]:
    """Hijri date of a Gregorian one, on the arithmetic calendar."""
    if not is_valid_gregorian(year, month, day):
        raise ValueError(f"{year}-{month:02d}-{day:02d} is not a day on the Gregorian calendar")
    return jdn_to_islamic(gregorian_to_jdn(year, month, day))


def islamic_to_gregorian(year: int, month: int, day: int) -> tuple[int, int, int]:
    """Gregorian date of a Hijri one, on the arithmetic calendar."""
    return jdn_to_gregorian(islamic_to_jdn(year, month, day))


def weekday_index(jdn: int) -> int:
    """0 for Monday through 6 for Sunday, the same numbering as Python's date."""
    return jdn % 7  # day 0, 1 January 4713 BC, was a Monday; 1 Muharram 1 AH fell on a Friday
