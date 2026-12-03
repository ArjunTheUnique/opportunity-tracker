#!/usr/bin/env python3
"""Deadline sweep for the Opportunity Tracker datasets.

Recomputes the Status column of each CSV from the closing date already recorded
in that row, so a page never shows something as open after its last date.

This job does NOT add new listings - that still needs a research pass. It only
keeps status, days-left and the counters honest between research runs.

Usage:
    python3 scripts/refresh_status.py            # rewrite the CSVs in place
    python3 scripts/refresh_status.py --check    # report only, change nothing
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATASETS = [
    ("newspapers/scholarships.csv", ["Deadline / Window (2026)", "Deadline / Window"]),
    ("newspapers/internships.csv", ["Deadline / Next Window (2026)", "Deadline / Next Window"]),
    ("newspapers/govt-jobs-exams.csv", ["Application Window", "Deadline"]),
    ("career-magazines/career-magazines-log.csv", ["Deadline / Window"]),
    ("live-exam-notifications/live-exam-notifications.csv", ["Deadline", "Application Window"]),
]

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}

# A date is treated as a closing date when it follows one of these cues.
CLOSE_CUE = re.compile(
    r"(till|until|upto|up to|to|closes?|closed|last date|deadline|extended to|extended till|apply by|by)\s*[:\-]?\s*$",
    re.IGNORECASE,
)

NUMERIC = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b|\b(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})\b")
TEXTUAL = re.compile(r"\b(\d{1,2})[\s-]([A-Za-z]{3,9})[\s-](\d{4})\b")


def _mk(y: int, m: int, d: int) -> dt.date | None:
    try:
        return dt.date(y, m, d)
    except ValueError:
        return None


def find_dates(text: str) -> list[tuple[dt.date, int]]:
    """Return [(date, match_start)] for every recognisable date in text."""
    out: list[tuple[dt.date, int]] = []
    for m in NUMERIC.finditer(text):
        if m.group(1):  # ISO
            d = _mk(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        else:  # dd-mm-yyyy / dd.mm.yyyy / dd/mm/yy
            y = int(m.group(6))
            y = y + 2000 if y < 100 else y
            d = _mk(y, int(m.group(5)), int(m.group(4)))
        if d:
            out.append((d, m.start()))
    for m in TEXTUAL.finditer(text):
        mon = MONTHS.get(m.group(2)[:4].lower()[:3])
        if mon:
            d = _mk(int(m.group(3)), mon, int(m.group(1)))
            if d:
                out.append((d, m.start()))
    return sorted(out, key=lambda x: x[1])


def closing_date(text: str) -> dt.date | None:
    """Best-effort closing date for a deadline/window string."""
    if not text:
        return None
    dates = find_dates(text)
    if not dates:
        return None
    # 1) a date directly preceded by a closing cue wins
    for d, pos in dates:
        head = text[max(0, pos - 30):pos]
        if CLOSE_CUE.search(head):
            return d
    # 2) otherwise the latest date mentioned (ranges read "from X to Y")
    return max(d for d, _ in dates)


def verdict(close: dt.date, today: dt.date) -> tuple[str, str]:
    days = (close - today).days
    if days < 0:
        return "closed", f"Closed - deadline passed ({close:%d-%b-%Y})"
    if days == 0:
        return "open", "Open now - closes today"
    return "open", f"Open now - closes {close:%d-%b-%Y} ({days} day{'s' if days != 1 else ''} left)"


def process(rel_path: str, deadline_cols: list[str], today: dt.date, check_only: bool) -> dict:
    path = ROOT / rel_path
    if not path.exists():
        return {"file": rel_path, "skipped": "missing"}
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    crlf = b"\r\n" in raw
    enc = "utf-8-sig" if bom else "utf-8"
    with path.open(encoding=enc, newline="") as fh:
        rows = list(csv.DictReader(fh))
        fields = list(rows[0].keys()) if rows else []

    status_col = "Status" if "Status" in fields else None
    if not status_col:
        return {"file": rel_path, "skipped": "no Status column"}

    col = next((c for c in deadline_cols if c in fields), None)
    if not col:
        return {"file": rel_path, "skipped": f"no deadline column of {deadline_cols}"}

    changed = reopened = 0
    open_now = 0
    for row in rows:
        close = closing_date(row.get(col, ""))
        if close is None:
            continue
        state, note = verdict(close, today)
        if state == "open":
            open_now += 1
        old = (row.get(status_col) or "").strip()
        old_l = old.lower()
        if old_l.startswith("closed") and state == "open":
            reopened += 1  # an extension after a closed row was written
        if state == "closed" and old_l.startswith("closed"):
            continue  # already closed; leave the recorded reason alone
        new = note
        if new != old:
            changed += 1
            row[status_col] = new

    if changed and not check_only:
        with path.open("w", encoding=enc, newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n" if crlf else "\n")
            w.writeheader()
            w.writerows(rows)

    return {
        "file": rel_path,
        "rows": len(rows),
        "status_changed": changed,
        "open_now": open_now,
        "reopened_after_extension": reopened,
        "deadline_column": col,
    }


def stamp_readme(today: dt.date, check_only: bool) -> str:
    """Keep the README's 'Last updated' line in step with the data."""
    path = ROOT / "README.md"
    if not path.exists():
        return "README.md missing"
    text = path.read_text(encoding="utf-8")
    new_line = f"Last updated: **{today.day} {today:%B %Y}**."
    updated, n = re.subn(r"Last updated: \*\*[^*]+\*\*\.", new_line, text, count=1)
    if not n:
        return "README date line not found"
    if updated == text:
        return "README date already current"
    if not check_only:
        path.write_text(updated, encoding="utf-8")
    return f"README date -> {new_line}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only, do not write")
    ap.add_argument("--date", help="override today (YYYY-MM-DD), for testing")
    ap.add_argument("--stamp-readme", action="store_true", help="also update the README date line")
    args = ap.parse_args()
    today = dt.date.fromisoformat(args.date) if args.date else dt.date.today()

    print(f"Deadline sweep as of {today:%d-%b-%Y}" + (" (check only)" if args.check else ""))
    total_changed = 0
    for rel, cols in DATASETS:
        res = process(rel, cols, today, args.check)
        if "skipped" in res:
            print(f"  skip {rel}: {res['skipped']}")
            continue
        total_changed += res["status_changed"]
        print(
            f"  {rel}: {res['rows']} rows, {res['open_now']} open now, "
            f"{res['status_changed']} statuses updated"
            + (f" ({res['reopened_after_extension']} reopened by extension)" if res["reopened_after_extension"] else "")
        )
    print(f"Total statuses updated: {total_changed}")
    if args.stamp_readme:
        print(f"  {stamp_readme(today, args.check)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
