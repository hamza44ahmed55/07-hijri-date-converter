"""The words for the numbers: month names, weekday names, and the digits.

Names are data, not logic, and they live here so that nothing else in the
package has to know Arabic to do arithmetic. Two languages, two sets of digits:
Arabic text here is written with the Arabic-Indic digits (٠١٢٣), which is what
a clerk writes on a form, and English with the ones most of the world uses.
"""

from __future__ import annotations

HIJRI_MONTHS_AR = (
    "محرم", "صفر", "ربيع الأول", "ربيع الآخر", "جمادى الأولى", "جمادى الآخرة",
    "رجب", "شعبان", "رمضان", "شوال", "ذو القعدة", "ذو الحجة",
)
HIJRI_MONTHS_EN = (
    "Muharram", "Safar", "Rabi al-Awwal", "Rabi al-Thani", "Jumada al-Ula", "Jumada al-Akhira",
    "Rajab", "Shaban", "Ramadan", "Shawwal", "Dhu al-Qada", "Dhu al-Hijja",
)
GREGORIAN_MONTHS_AR = (
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
)
GREGORIAN_MONTHS_EN = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)
WEEKDAYS_AR = ("الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد")
WEEKDAYS_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
_TRANSLATION = str.maketrans("0123456789", ARABIC_INDIC)


def digits(number: int | str, lang: str = "ar") -> str:
    """Write a number in the digits of that language."""
    text = str(number)
    return text.translate(_TRANSLATION) if lang == "ar" else text


def hijri_month(month: int, lang: str = "ar") -> str:
    """The name of a Hijri month."""
    if not 1 <= month <= 12:
        raise ValueError(f"month {month} is not a Hijri month (1 to 12)")
    return (HIJRI_MONTHS_AR if lang == "ar" else HIJRI_MONTHS_EN)[month - 1]


def gregorian_month(month: int, lang: str = "ar") -> str:
    """The name of a Gregorian month."""
    if not 1 <= month <= 12:
        raise ValueError(f"month {month} is not a Gregorian month (1 to 12)")
    return (GREGORIAN_MONTHS_AR if lang == "ar" else GREGORIAN_MONTHS_EN)[month - 1]


def weekday(index: int, lang: str = "ar") -> str:
    """The name of a weekday, 0 being Monday."""
    if not 0 <= index <= 6:
        raise ValueError(f"{index} is not a weekday (0 to 6)")
    return (WEEKDAYS_AR if lang == "ar" else WEEKDAYS_EN)[index]


def gregorian_text(year: int, month: int, day: int, lang: str = "ar") -> str:
    """A Gregorian date as a person writes it."""
    return f"{digits(day, lang)} {gregorian_month(month, lang)} {digits(year, lang)}"


def hijri_text(year: int, month: int, day: int, lang: str = "ar") -> str:
    """A Hijri date as a person writes it."""
    return f"{digits(day, lang)} {hijri_month(month, lang)} {digits(year, lang)}"


def iso(year: int, month: int, day: int) -> str:
    """The machine form, always with Latin digits and leading zeros."""
    return f"{year:04d}-{month:02d}-{day:02d}"
