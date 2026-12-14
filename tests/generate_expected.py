#!/usr/bin/env python3
"""Write the fixture the browser test replays.

The Python package is the reference: whatever it says for these dates is what
the page has to say too, and the browser test fails when the two drift apart.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hijri import calendar, convert, names  # noqa: E402

GREGORIAN = [
    (2026, 1, 1), (2026, 2, 28), (2026, 3, 20), (2026, 6, 15), (2026, 9, 1),
    (2026, 12, 14), (2026, 12, 31), (2024, 2, 29), (2025, 3, 1), (2000, 1, 1),
]
HIJRI = [
    (1445, 9, 1), (1446, 9, 1), (1447, 1, 1), (1448, 7, 4), (1448, 12, 29), (1447, 12, 30),
    (1440, 1, 1), (1500, 12, 29),
]


def one(day: convert.Day) -> dict:
    """One day, in the shape the page and the test both use."""
    return {
        "jdn": day.jdn,
        "gregorian": names.iso(*day.gregorian),
        "hijri": names.iso(*day.hijri),
        "weekday": day.weekday_text("en"),
    }


def main() -> None:
    """Build the fixture and write it beside this file."""
    payload = {
        "from_gregorian": [],
        "from_hijri": [],
        "months": {},
        "epoch": one(convert.Day(calendar.ISLAMIC_EPOCH_JDN)),
    }
    for year, month, day in GREGORIAN:
        conversion = convert.from_gregorian(year, month, day)
        payload["from_gregorian"].append({
            "input": names.iso(year, month, day),
            "day": one(conversion.day),
            "candidates": [one(item) for item in conversion.candidates()],
        })
    for year, month, day in HIJRI:
        payload["from_hijri"].append({
            "input": names.iso(year, month, day),
            "day": one(convert.from_hijri(year, month, day).day),
        })
    payload["months"]["gregorian_2026_12"] = [one(day) for day in convert.gregorian_month_days(2026, 12)]
    payload["months"]["hijri_1448_07"] = [one(day) for day in convert.hijri_month_days(1448, 7)]
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expected-conversions.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=1, sort_keys=True)
        handle.write("\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
