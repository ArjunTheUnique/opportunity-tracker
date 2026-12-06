#!/usr/bin/env python3
"""Keep the career roadmap page honest between research runs.

The page carries a hard closing date on every lane that has one. This job
recomputes, from today's date:

  * the days-left badge on each dated lane, flipping it to Closed once the
    date passes
  * the descriptive verdict chip on a lane whose window has closed
  * the "statuses refreshed" stamp in the header
  * the "Open today" counter, which counts windows still taking applications
    and that are not already closed to this profile on age

It never invents a date. A lane with no recorded closing date is left alone.
Run from the repository root, or from the scheduled workflow.

Usage:
    python3 scripts/sync_roadmap.py --check   # report only
    python3 scripts/sync_roadmap.py           # rewrite the page
    python3 scripts/sync_roadmap.py --today 2026-12-20 --check   # test a date
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "personal-roadmap" / "Mechanical_Career_Roadmap.html"

ROW = re.compile(r'<tr data-id="([^"]+)" data-close="([^"]*)"(.*?)</tr>', re.S)
DAYS = re.compile(
    r'<span class="chip [^"]* js-days" id="([^"]+)" data-close="([^"]*)">[^<]*</span>')
STATUS_CHIP = re.compile(r'<span class="chip (c-[a-z]+)">([^<]*)</span>')
STAMP = re.compile(r'(statuses refreshed <span id="refreshed">)[^<]*(</span>)')
OPEN_COUNT = re.compile(r'(<b id="stat-open">)\d+(</b>)')


def fmt(d: dt.date) -> str:
    return "%d %s %d" % (d.day, d.strftime("%b"), d.year)


def badge(close: dt.date, today: dt.date) -> tuple[str, str]:
    days = (close - today).days
    if days < 0:
        return "c-shut", "Closed %s" % fmt(close)
    if days == 0:
        return "c-shut", "Closes today"
    if days <= 30:
        return "c-exp", "Closes in %d day%s" % (days, "" if days == 1 else "s")
    return "c-watch", "%d days left" % days


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only, change nothing")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD), for testing")
    args = ap.parse_args()

    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    if not PAGE.exists():
        print("roadmap page not found:", PAGE)
        return 1

    html = PAGE.read_text(encoding="utf-8")
    original = html
    changes: list[str] = []
    open_today = 0
    dated = 0

    def fix_row(match: re.Match) -> str:
        nonlocal open_today, dated
        ident, close_s, inner = match.group(1), match.group(2), match.group(3)
        if not close_s:
            return match.group(0)

        close = dt.date.fromisoformat(close_s)
        dated += 1
        cls, text = badge(close, today)

        # Read the lane's own verdict first: a lane already closed to this
        # profile on age is not an open opportunity even inside its window.
        chip = STATUS_CHIP.search(inner)
        already_shut = bool(chip) and chip.group(2).lower().startswith("closed")
        if close >= today and not already_shut:
            open_today += 1

        def fix_days(dm: re.Match) -> str:
            changes.append("%s: %s -> %s" % (ident, close_s, text))
            return ('<span class="chip %s js-days" id="%s" data-close="%s">%s</span>'
                    % (cls, dm.group(1), dm.group(2), text))

        inner = DAYS.sub(fix_days, inner)

        if close < today and not already_shut:
            def fix_chip(cm: re.Match) -> str:
                changes.append("%s: status -> Closed %s" % (ident, fmt(close)))
                return '<span class="chip c-shut">Closed %s</span>' % fmt(close)

            inner = STATUS_CHIP.sub(fix_chip, inner, count=1)

        return '<tr data-id="%s" data-close="%s"%s</tr>' % (ident, close_s, inner)

    html = ROW.sub(fix_row, html)
    html = STAMP.sub(lambda m: m.group(1) + fmt(today) + m.group(2), html)
    html = OPEN_COUNT.sub(lambda m: m.group(1) + str(open_today) + m.group(2), html)

    print("dated lanes: %d | open today: %d | %s" % (dated, open_today, fmt(today)))
    for line in changes:
        print("  " + line)

    if html == original:
        print("no change")
        return 0
    if args.check:
        print("would rewrite", PAGE)
        return 0
    PAGE.write_text(html, encoding="utf-8")
    print("rewrote", PAGE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
