"""Date parsing and ISO week helpers used by the dateinfo command."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

WEEKDAY_NAMES = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)

MAX_RANGE_DAYS = 366


class DateInfoError(ValueError):
    """Raised when a date string or a range value cannot be used."""


def parse_date(text: str) -> date:
    """Turn an ISO date string into a date object."""
    try:
        return date.fromisoformat(text.strip())
    except (AttributeError, ValueError) as exc:
        raise DateInfoError(f"not a valid ISO date: {text!r}") from exc


def parse_range(text: str) -> int:
    """Validate the number of days to report."""
    try:
        days = int(str(text).strip())
    except (TypeError, ValueError) as exc:
        raise DateInfoError(f"range must be a whole number: {text!r}") from exc
    if days < 1 or days > MAX_RANGE_DAYS:
        raise DateInfoError(f"range must be between 1 and {MAX_RANGE_DAYS} days")
    return days


@dataclass(frozen=True)
class DayInfo:
    """Everything the reporter knows about a single calendar date."""

    day: date
    weekday: str
    iso_year: int
    iso_week: int
    iso_weekday: int

    @property
    def label(self) -> str:
        """ISO week label such as 2024-W09."""
        return f"{self.iso_year}-W{self.iso_week:02d}"

    @property
    def is_weekend(self) -> bool:
        return self.iso_weekday >= 6

    def as_dict(self) -> dict:
        return {
            "date": self.day.isoformat(),
            "weekday": self.weekday,
            "iso_year": self.iso_year,
            "iso_week": self.iso_week,
            "iso_weekday": self.iso_weekday,
            "label": self.label,
        }


def describe(day: date) -> DayInfo:
    """Build the DayInfo record for one date."""
    iso = day.isocalendar()
    return DayInfo(
        day=day,
        weekday=WEEKDAY_NAMES[day.weekday()],
        iso_year=iso.year,
        iso_week=iso.week,
        iso_weekday=iso.weekday,
    )


def build_report(start: date, days: int) -> list:
    """Return one DayInfo per day, starting at start and moving forward."""
    if days < 1:
        raise DateInfoError("report needs at least one day")
    return [describe(start + timedelta(days=offset)) for offset in range(days)]


def summarize(report: list) -> dict:
    """Count days and weekends and list the ISO weeks that were touched."""
    if not report:
        raise DateInfoError("cannot summarize an empty report")
    weeks = sorted({info.label for info in report})
    weekends = sum(1 for info in report if info.is_weekend)
    return {
        "days": len(report),
        "weekend_days": weekends,
        "iso_weeks": weeks,
        "start": report[0].day.isoformat(),
        "end": report[-1].day.isoformat(),
    }
