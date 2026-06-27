# dateinfo-cli

Report the weekday and ISO week for every date in a range. It is a small
helper for reading webhook payload timestamps and working out which calendar
week the retries landed in.

## Quick start

```console
$ python -m dateinfo.cli 2024-02-29 --range 7
date        weekday    iso week
---------------------------------
2024-02-29  Thursday   2024-W09
2024-03-01  Friday     2024-W09
2024-03-02  Saturday   2024-W09
2024-03-03  Sunday     2024-W09
2024-03-04  Monday     2024-W10
2024-03-05  Tuesday    2024-W10
2024-03-06  Wednesday  2024-W10
```

Nothing outside the standard library is needed for a checkout. To get the
`dateinfo` command on your path:

```console
$ python -m pip install --editable .
```

## Options

| argument | meaning |
| --- | --- |
| `start` | first date, ISO form `YYYY-MM-DD` |
| `--range N` | how many days to report, 1 to 366, default 7 |
| `--json` | print the JSON document instead of the table |
| `--weekends-only` | keep only Saturday and Sunday rows |

Exit codes: `0` when rows were printed, `1` when `--weekends-only` found
nothing, `2` when the date or the range could not be parsed.

## How it works

Each date goes through `datetime.date.isocalendar()`, which returns the ISO
year, week and weekday. That is why 2021-01-01 shows up as `2020-W53`: the ISO
week year does not always match the calendar year. Leap days come straight from
the standard library, so 2024-02-29 reports as a Thursday in week 9.

`--range` is capped at 366 days so a typo cannot print a decade of rows.

## JSON output

```console
$ python -m dateinfo.cli 2024-02-29 --range 1 --json
{
  "summary": {
    "days": 1,
    "weekend_days": 0,
    "iso_weeks": [
      "2024-W09"
    ],
    "start": "2024-02-29",
    "end": "2024-02-29"
  },
  "days": [
    {
      "date": "2024-02-29",
      "weekday": "Thursday",
      "iso_year": 2024,
      "iso_week": 9,
      "iso_weekday": 4,
      "label": "2024-W09"
    }
  ]
}
```

## Project layout

- `dateinfo/core.py` - date parsing, the `DayInfo` record and the summary.
- `dateinfo/cli.py` - argparse wiring plus table and JSON output.
- `tests/` - unittest suites for the helpers and the command.

## Development and tests

```console
$ python -m unittest discover -s tests -v
```

## Limitations

Everything is treated as a plain calendar date, so there is no time zone or
timestamp conversion. Weeks always follow ISO 8601.

MIT licensed, see `LICENSE`.
