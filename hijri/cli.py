"""Command line for the converter.

Exit codes carry the answer, because a script needs to tell the difference:
  0  every date converted
  1  some lines of the file could not be read, and are reported
  2  nothing could be done (bad arguments, missing file, a date that is not real)
"""

from __future__ import annotations

import argparse
import json
import sys

from hijri import batch, convert, formatting, names

EXIT_CLEAN = 0
EXIT_PROBLEMS = 1
EXIT_FAILED = 2


class CliError(Exception):
    """A problem the person can fix, printed without a traceback."""


class Parser(argparse.ArgumentParser):
    """argparse that raises CliError instead of dumping usage."""

    def error(self, message: str) -> None:  # type: ignore[override]
        raise CliError(message)


def build_parser() -> Parser:
    """The command line surface."""
    parser = Parser(prog="hijri_date.py")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)

    def common(sp: Parser) -> None:
        sp.add_argument("--lang", default="ar", choices=["ar", "en"])
        sp.add_argument("--json", action="store_true")

    one = sub.add_parser("convert")
    one.add_argument("dates", nargs="+", help="2026-12-14, or 1448-07-04 with --hijri")
    one.add_argument("--hijri", action="store_true", help="the dates given are Hijri")
    common(one)

    common(sub.add_parser("today"))

    month = sub.add_parser("month")
    month.add_argument("month", help="2026-12 for a Gregorian month, or 1448-07 with --hijri")
    month.add_argument("--hijri", action="store_true", help="the month given is Hijri")
    common(month)

    many = sub.add_parser("batch")
    many.add_argument("--in", dest="source", required=True, help="a file with one date a line")
    many.add_argument("--hijri", action="store_true", help="the dates in the file are Hijri")
    many.add_argument("--out", default=None, help="where to write the converted rows as CSV")
    common(many)
    return parser


def payload(conversion: convert.Conversion) -> dict:
    """One conversion as JSON, with the neighbours that make it honest."""
    day = conversion.day
    return {
        "source": conversion.source,
        "gregorian": names.iso(*day.gregorian),
        "hijri": names.iso(*day.hijri),
        "weekday": day.weekday_text("en"),
        "jdn": day.jdn,
        "candidates": [
            {"gregorian": names.iso(*other.gregorian),
             "hijri": names.iso(*other.hijri) if other.in_hijri else None}
            for other in conversion.candidates()
        ],
    }


def cmd_convert(args: argparse.Namespace) -> int:
    results = []
    notes = []
    for value in args.dates:
        try:
            year, month, day, warning = batch.parse_line(value, hijri=args.hijri)
            conversion = convert.from_hijri(year, month, day) if args.hijri else convert.from_gregorian(year, month, day)
        except ValueError as error:
            raise CliError(f"{value}: {error}") from error
        results.append(conversion)
        notes.append(warning)
    if args.json:
        items = []
        for conversion, warning in zip(results, notes):
            item = payload(conversion)
            item["warning"] = warning
            items.append(item)
        print(json.dumps(items, ensure_ascii=False, indent=1))
        return EXIT_CLEAN
    blocks = []
    for conversion, warning in zip(results, notes):
        blocks.append(formatting.conversion_text(conversion, args.lang))
        blocks.append(formatting.candidates_text(conversion, args.lang))
        if warning:
            blocks.append(f"{formatting.label(args.lang, 'warnings')}: {warning}")
    print("\n\n".join(blocks))
    return EXIT_CLEAN


def cmd_today(args: argparse.Namespace) -> int:
    conversion = convert.today()
    if args.json:
        print(json.dumps(payload(conversion), ensure_ascii=False, indent=1))
        return EXIT_CLEAN
    print(formatting.conversion_text(conversion, args.lang))
    return EXIT_CLEAN


def cmd_month(args: argparse.Namespace) -> int:
    text = args.month.strip()
    parts = text.replace("/", "-").split("-")
    if len(parts) != 2 or not all(part.isdigit() for part in parts):
        raise CliError("a month looks like 2026-12 (or 1448-07 with --hijri)")
    year, month = (int(part) for part in parts)
    try:
        days = (convert.hijri_month_days if args.hijri else convert.gregorian_month_days)(year, month)
    except ValueError as error:
        raise CliError(str(error)) from error
    if args.json:
        print(json.dumps(
            [{"gregorian": names.iso(*day.gregorian), "hijri": names.iso(*day.hijri),
              "weekday": day.weekday_text("en")} for day in days],
            ensure_ascii=False, indent=1,
        ))
        return EXIT_CLEAN
    print(formatting.month_text(days, args.lang))
    return EXIT_CLEAN


def cmd_batch(args: argparse.Namespace) -> int:
    try:
        result = batch.convert_file(args.source, hijri=args.hijri)
    except OSError as error:
        raise CliError(f"cannot read {args.source}: {error.strerror or error}") from error
    out = args.out
    if out:
        with open(out, "w", encoding="utf-8", newline="") as handle:
            handle.write(batch.to_csv(result))
    if args.json:
        print(json.dumps({
            "rows": len(result.rows),
            "problems": len(result.problems),
            "reasons": result.reasons(),
            "out": out,
            "converted": [
                {"line": row.line_no, "input": row.source,
                 "gregorian": names.iso(*row.day.gregorian), "hijri": names.iso(*row.day.hijri),
                 "warning": row.warning}
                for row in result.rows
            ],
            "unreadable": [
                {"line": problem.line_no, "text": problem.text, "reason": problem.reason}
                for problem in result.problems
            ],
        }, ensure_ascii=False, indent=1))
    else:
        print(f"{formatting.label(args.lang, 'rows')}: {len(result.rows) + len(result.problems)}   "
              f"{formatting.label(args.lang, 'read')}: {len(result.rows)}   "
              f"{formatting.label(args.lang, 'problems')}: {len(result.problems)}")
        warnings = [row for row in result.rows if row.warning]
        if warnings:
            print()
            print(formatting.table(
                [formatting.label(args.lang, "line"), formatting.label(args.lang, "warnings")],
                [[str(row.line_no), row.warning] for row in warnings],
            ))
        if result.problems:
            print()
            print(formatting.table(
                [formatting.label(args.lang, "line"), formatting.label(args.lang, "reason"),
                 formatting.label(args.lang, "text")],
                [[str(problem.line_no), problem.reason, problem.text] for problem in result.problems],
            ))
        if out:
            print()
            print(f"{formatting.label(args.lang, 'wrote')}: {out}")
    return EXIT_PROBLEMS if result.problems else EXIT_CLEAN


HANDLERS = {"convert": cmd_convert, "today": cmd_today, "month": cmd_month, "batch": cmd_batch}


def main(argv: list[str] | None = None) -> int:
    """Run one command and return the exit code."""
    argv = sys.argv[1:] if argv is None else argv
    try:
        if argv and argv[0] in ("-h", "--help", "help"):
            print("usage: hijri_date.py <command> [options]")
            print("commands: " + ", ".join(HANDLERS))
            print("  convert 2026-12-14            both calendars for one or more dates")
            print("  convert --hijri 1448-07-04    the other way round")
            print("  today                         today in both calendars")
            print("  month 2026-12                 a whole month, both calendars a line")
            print("  batch --in dates.txt --out dates.csv")
            print("exit: 0 converted, 1 some lines unreadable, 2 failed")
            return EXIT_CLEAN
        if not argv:
            raise CliError("no command given (use one of: " + ", ".join(HANDLERS) + ")")
        if argv[0] not in HANDLERS:
            raise CliError(f"unknown command: {argv[0]} (use one of: " + ", ".join(HANDLERS) + ")")
        args = build_parser().parse_args(argv)
        return HANDLERS[args.command](args)
    except CliError as error:
        message = str(error)
    except ValueError as error:
        message = str(error)
    except OSError as error:
        message = f"cannot read or write a file: {error.filename or error}"
    except Exception as error:  # never show a traceback to the person holding the form
        message = f"unexpected error: {error}"
    print(f"error: {' '.join(message.split())}", file=sys.stderr)
    return EXIT_FAILED
