"""Command line entry point for the dateinfo reporter."""

from __future__ import annotations

import argparse
import json
import sys

from .core import (
    DateInfoError,
    build_report,
    parse_date,
    parse_range,
    summarize,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dateinfo",
        description="Report the weekday and ISO week for a range of dates.",
    )
    parser.add_argument("start", help="first date in ISO form, for example 2024-02-29")
    parser.add_argument(
        "--range",
        dest="days",
        default="7",
        metavar="N",
        help="how many days to report, 1 to 366 (default: 7)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print a JSON document instead of the table",
    )
    parser.add_argument(
        "--weekends-only",
        action="store_true",
        help="keep only Saturday and Sunday rows",
    )
    return parser


def format_table(report: list) -> str:
    header = f"{'date':<10}  {'weekday':<9}  {'iso week':<8}"
    lines = [header, "-" * len(header)]
    for info in report:
        lines.append(f"{info.day.isoformat():<10}  {info.weekday:<9}  {info.label:<8}")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        start = parse_date(args.start)
        days = parse_range(args.days)
    except DateInfoError as exc:
        parser.error(str(exc))

    report = build_report(start, days)
    if args.weekends_only:
        rows = [info for info in report if info.is_weekend]
    else:
        rows = report

    if not rows:
        print("no weekend days in that range", file=sys.stderr)
        return 1

    if args.json:
        payload = {
            "summary": summarize(report),
            "days": [info.as_dict() for info in rows],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_table(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
