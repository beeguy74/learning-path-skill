#!/usr/bin/env python3
"""Session dates, plan heading checks and routine schedules for the study-coach skill.
Run with -h for usage. Python weekdays are Monday = 0; cron output uses Sunday = 0."""
import argparse
import re
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
EM_DASH = "\u2014"
BOM = "\ufeff"
WEEKDAYS_HELP = "mon-sat, mon,wed,fri or mon-wed,fri; a range may wrap through Sunday, e.g. sat-mon"
CANDIDATE = re.compile(r"^[ \t]*#{1,6}\s*Day\s*\d")
PLACEHOLDER = re.compile(r"^[ \t]*#{1,6}\s*(Day\s+N\b|\{\{)")
CONTRACT = re.compile(r"^### Day (\d+) " + EM_DASH + " (" + "|".join(DOW) + r") (\d{4}-\d{2}-\d{2})$")
_DAY_INDEX = {name.lower(): i for i, name in enumerate(DOW)}


def parse_weekdays(spec: str) -> set[int]:
    days = set()
    for part in spec.lower().replace(" ", "").split(","):
        ends = part.split("-")
        if len(ends) > 2 or any(e not in _DAY_INDEX for e in ends):
            raise ValueError(f"unknown weekday {part!r} in {spec!r}; use mon..sun")
        first, last = _DAY_INDEX[ends[0]], _DAY_INDEX[ends[-1]]
        days.update((first + i) % 7 for i in range((last - first) % 7 + 1))
    return days


def session_dates(start: date, weekdays: set[int], skip: set[date],
                  sessions: int | None, end: date | None) -> list[date]:
    if sessions is None and end is None:
        raise ValueError("give a number of sessions or an end date")
    if not weekdays:
        raise ValueError("no working weekdays")
    if sessions is not None and sessions < 1:
        raise ValueError("the number of sessions must be at least 1")
    if end is not None and start > end:
        raise ValueError(f"start {start} is after end {end}")
    out = []
    day = start
    while (sessions is None or len(out) < sessions) and (end is None or day <= end):
        if day.weekday() in weekdays and day not in skip:
            out.append(day)
        day += timedelta(days=1)
    return out


def heading(n: int, d: date) -> str:
    return f"### Day {n} {EM_DASH} {DOW[d.weekday()]} {d.isoformat()}"


def _scan(text: str) -> tuple[list[str], list[tuple[int, date]]]:
    errors = []
    sessions = []
    candidates = 0
    for no, line in enumerate(text.removeprefix(BOM).splitlines(), 1):
        placeholder = PLACEHOLDER.match(line)
        if not placeholder and not CANDIDATE.match(line):
            continue
        bad = False
        if line[0] in " \t":
            errors.append(f"line {no}: indented heading: session headings start at column 1")
            bad = True
        if placeholder:
            errors.append(f"line {no}: template placeholder heading left in the plan")
            continue
        candidates += 1
        stripped = line.lstrip(" \t")
        level = len(stripped) - len(stripped.lstrip("#"))
        if level != 3:
            errors.append(f"line {no}: wrong heading level ({level} '#'), session headings use '###'")
            bad = True
        if EM_DASH not in line:
            errors.append(f"line {no}: em dash (U+2014) expected after the day number, not a hyphen or en dash")
            bad = True
        if bad:
            continue
        m = CONTRACT.match(line)
        if not m:
            errors.append(f"line {no}: malformed heading, expected exactly '### Day N {EM_DASH} Dow YYYY-MM-DD'")
            continue
        n, dow, iso = int(m[1]), m[2], m[3]
        try:
            d = date.fromisoformat(iso)
        except ValueError:
            errors.append(f"line {no}: invalid date {iso}")
            continue
        if DOW[d.weekday()] != dow:
            errors.append(f"line {no}: weekday {dow} does not match {iso}, which is a {DOW[d.weekday()]}")
        if sessions:
            prev_n, prev_d = sessions[-1]
            if n == prev_n:
                errors.append(f"line {no}: duplicate Day {n}")
            elif n != prev_n + 1:
                errors.append(f"line {no}: numbering gap, Day {n} follows Day {prev_n} (expected Day {prev_n + 1})")
            if d <= prev_d:
                errors.append(f"line {no}: date {iso} is not after the previous session date {prev_d}")
        sessions.append((n, d))
    if not candidates:
        errors.append(f"line 0: no session headings ('### Day N {EM_DASH} Dow YYYY-MM-DD') found")
    return errors, sessions


def check_plan(text: str) -> list[str]:
    return _scan(text)[0]


def _parse_time(local_time: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", local_time)
    if not m or int(m[1]) > 23 or int(m[2]) > 59:
        raise ValueError(f"bad time {local_time!r}; use HH:MM, 00:00 to 23:59")
    return int(m[1]), int(m[2])


def _zone(tz: str) -> ZoneInfo:
    error = ValueError(f"unknown time zone {tz!r}; use an IANA name such as Europe/Paris")
    if "/" not in tz and tz != "UTC":
        raise error
    try:
        return ZoneInfo(tz)
    except (ZoneInfoNotFoundError, ValueError):
        raise error from None


def _cron_days(weekdays: set[int]) -> str:
    if not weekdays:
        raise ValueError("no working weekdays")
    nums = sorted({(d + 1) % 7 for d in weekdays})
    parts = []
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        parts.append(str(nums[i]) if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ",".join(parts)


def cron_tz(tz: str, local_time: str, weekdays: set[int]) -> str:
    _zone(tz)
    hour, minute = _parse_time(local_time)
    return f"CRON_TZ={tz} {minute} {hour} * * {_cron_days(weekdays)}"


def cron_utc(tz: str, local_time: str, weekdays: set[int], on: date) -> str:
    hour, minute = _parse_time(local_time)
    local = datetime.combine(on, time(hour, minute), tzinfo=_zone(tz))
    utc = local.astimezone(timezone.utc)
    shift = (utc.date() - on).days
    days = {(d + shift) % 7 for d in weekdays}
    return f"{utc.minute} {utc.hour} * * {_cron_days(days)}"


def dst_changes(tz: str, local_time: str, weekdays: set[int],
                first: date, last: date) -> list[tuple[date, str]]:
    changes = []
    prev = cron_utc(tz, local_time, weekdays, first)
    day = first + timedelta(days=1)
    while day <= last:
        cur = cron_utc(tz, local_time, weekdays, day)
        if cur != prev:
            changes.append((day, cur))
            prev = cur
        day += timedelta(days=1)
    return changes


def _iso_arg(value: str) -> date:
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"bad date {value!r}; use YYYY-MM-DD") from None


def _weekdays_arg(value: str) -> set[int]:
    try:
        return parse_weekdays(value)
    except ValueError as e:
        raise argparse.ArgumentTypeError(str(e)) from None


def _positive_arg(value: str) -> int:
    if not value.isdigit() or int(value) < 1:
        raise argparse.ArgumentTypeError(f"expected a whole number of at least 1, got {value!r}")
    return int(value)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="plan_dates.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("dates", help="print one session heading per line")
    p.add_argument("--start", type=_iso_arg, required=True)
    p.add_argument("--weekdays", type=_weekdays_arg, required=True, help=WEEKDAYS_HELP)
    p.add_argument("--skip", type=_iso_arg, nargs="+", action="extend", default=[], help="days off")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--sessions", type=_positive_arg)
    group.add_argument("--end", type=_iso_arg)
    p.add_argument("--first-day", type=_positive_arg, default=1, help="number of the first heading")
    p.set_defaults(parser=p)

    p = sub.add_parser("check", help="validate the session headings of a plan.md")
    p.add_argument("plan", type=Path)
    p.set_defaults(parser=p)

    p = sub.add_parser("cron", help="print the CRON_TZ and UTC schedules and daylight-saving changes")
    p.add_argument("--tz", required=True, help="IANA zone, e.g. Europe/Paris")
    p.add_argument("--time", required=True, help="local push time HH:MM")
    p.add_argument("--weekdays", type=_weekdays_arg, required=True, help=WEEKDAYS_HELP)
    p.add_argument("--from", dest="first", type=_iso_arg, required=True)
    p.add_argument("--to", dest="last", type=_iso_arg, required=True)
    p.set_defaults(parser=p)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.command == "dates":
        try:
            days = session_dates(args.start, args.weekdays, set(args.skip), args.sessions, args.end)
        except ValueError as e:
            args.parser.error(str(e))
        if not days:
            args.parser.error("no session dates in that range")
        for i, d in enumerate(days):
            print(heading(args.first_day + i, d))
        return 0
    if args.command == "check":
        try:
            text = args.plan.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            args.parser.error(f"cannot read {args.plan}: {e}")
        errors, sessions = _scan(text)
        if errors:
            for e in errors:
                print(f"ERROR {e}")
            return 1
        print(f"OK: {len(sessions)} sessions, first {sessions[0][1]}, last {sessions[-1][1]}")
        return 0
    if args.first > args.last:
        args.parser.error(f"--from {args.first} is after --to {args.last}")
    try:
        print(f"cron_tz: {cron_tz(args.tz, args.time, args.weekdays)}")
        print(f"cron: {cron_utc(args.tz, args.time, args.weekdays, args.first)}")
        for day, expr in dst_changes(args.tz, args.time, args.weekdays, args.first, args.last):
            print(f"dst: {day} -> {expr}")
    except ValueError as e:
        args.parser.error(str(e))
    return 0


if __name__ == "__main__":
    sys.exit(main())
