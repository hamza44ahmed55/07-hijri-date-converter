#!/usr/bin/env python3
"""Both calendars for one date, a month of dates, or a file of dates.

    python3 hijri_date.py convert 2026-12-14
    python3 hijri_date.py convert --hijri 1448-07-04
    python3 hijri_date.py month 2026-12
    python3 hijri_date.py batch --in dates.txt --out dates.csv
"""

import sys

from hijri.cli import main

if __name__ == "__main__":
    sys.exit(main())
