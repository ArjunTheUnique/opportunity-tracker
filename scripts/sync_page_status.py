#!/usr/bin/env python3
"""Push the CSV Status column into the HTML pages.

Each finder page carries its whole dataset as inline `const DATA = [...]` JSON,
so a deadline sweep on the CSVs alone leaves the pages showing stale
open/closed badges and counters. This rewrites, for every entry on a page:

  * its status code (open / closed / rolling / tba / upcoming)
  * its status note, where the page has one
  * the page's own counters and "status refreshed" date

It never invents a status: a row whose CSV status cannot be read is left alone.

Usage:
    python3 scripts/sync_page_status.py --check   # report only
    python3 scripts/sync_page_status.py           # rewrite the pages
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = dt.date.today()

DATASETS = [
    {
        "html": "newspapers/Opportunity_Finder.html",
        "csvs": [
            ("newspapers/scholarships.csv", "Scheme Name"),
            ("newspapers/internships.csv", "Program Name"),
            ("newspapers/govt-jobs-exams.csv", "Notification / Exam"),
        ],
        "page_key": ["name"],
        "csv_key": [0],
        "note_field": "statusNote",
        "date_patterns": [r"(status refreshed )\d{1,2} [A-Za-z]{3,9} \d{4}"],
        "counters": [
            ("entries", lambda d: len(d)),
            ("scholarships", lambda d: sum(1 for x in d if x.get("type") == "scholarship")),
            ("internships", lambda d: sum(1 for x in d if x.get("type") == "internship")),
            ("govt jobs", lambda d: sum(1 for x in d if x.get("type") == "govtjob")),
        ],
    },
    {
        "html": "career-magazines/Career_Magazine_Finder.html",
        "csvs": [("career-magazines/career-magazines-log.csv", "Name")],
        "page_key": ["name", "mag"],
        "csv_key": [0, "Magazine"],
        "note_field": None,
        "counters": [("entries", lambda d: len(d))],
        "date_patterns": [r"(updated )\d{1,2} [A-Za-z]{3,9} \d{4}"],
    },
    {
        "html": "live-exam-notifications/Live_Exam_Notifications.html",
        "csvs": [("live-exam-notifications/live-exam-notifications.csv", "Notification")],
        "page_key": ["name"],
        "csv_key": [0],
        "note_field": None,
        "counters": [
            ("notifications", lambda d: len(d)),
            ("open now", lambda d: sum(1 for x in d if x.get("status") == "open")),
            ("recruitments", lambda d: sum(1 for x in d if x.get("type") == "recruitment")),
            ("entrance exams", lambda d: sum(1 for x in d if x.get("type") in ("entrance-exam", "entrance"))),
        ],
        "date_patterns": [
            r"(status refreshed )\d{1,2} [A-Za-z]{3,9} \d{4}",
            r"(Last verified )\d{1,2} [A-Za-z]{3,9} \d{4}",
            r"(as of )\d{1,2} [A-Za-z]{3,9} \d{4}",
            r"(Status reflects the position on )\d{1,2} [A-Za-z]{3,9} \d{4}",
        ],
    },
]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip()).lower()


def status_code(text: str) -> str | None:
    """Map a CSV Status string to the page's status vocabulary."""
    t = (text or "").strip().lower()
    if not t:
        return None
    if t.startswith("rolling") or t.startswith("annual cycle"):
        return "rolling"
    if t.startswith("open"):
        return "open"
    if t.startswith("closed"):
        return "closed"
    if t.startswith("tba") or "watch portal" in t:
        return "tba"
    if t.startswith("upcoming"):
        return "upcoming"
    return None


def find_array(h: str) -> tuple[int, int] | None:
    m = re.search(r"const DATA = (\[)", h)
    if not m:
        return None
    start = m.start(1)
    depth, i, in_str, esc = 0, start, False, False
    while i < len(h):
        c = h[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    return start, i
        i += 1
    return None


def load_csv_index(cfg: dict) -> dict[tuple, str]:
    idx: dict[tuple, str] = {}
    for path, name_col in cfg["csvs"]:
        f = ROOT / path
        if not f.exists():
            continue
        with f.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                key = [norm(row.get(name_col, ""))]
                for extra in cfg["csv_key"][1:]:
                    key.append(norm(row.get(extra, "")))
                idx[tuple(key)] = row.get("Status", "")
    return idx


def update_counters(h: str, cfg: dict, data: list[dict]) -> tuple[str, list[str]]:
    """Rewrite the header statline numbers for this page."""
    changed = []
    for label, fn in cfg["counters"]:
        want = fn(data)
        pat = re.compile(r"<b>(\d+)</b><span>" + re.escape(label) + r"</span>")
        m = pat.search(h)
        if not m:
            continue
        if int(m.group(1)) != want:
            h = h[:m.start(1)] + str(want) + h[m.end(1):]
            changed.append(f"{label}: {m.group(1)} -> {want}")
    stamp = f"{TODAY.day} {TODAY:%b} {TODAY.year}"
    for pattern in cfg.get("date_patterns", []):
        pat = re.compile(pattern)
        if not pat.search(h):
            continue
        updated = pat.sub(lambda m: m.group(1) + stamp, h)
        if updated != h:
            h = updated
            changed.append(f"{pat.search(h).group(0).split(' ')[0]} date -> {stamp}")
    return h, changed


def sync(cfg: dict, check_only: bool) -> dict:
    path = ROOT / cfg["html"]
    if not path.exists():
        return {"html": cfg["html"], "skipped": "missing"}
    h = path.read_text(encoding="utf-8")
    span = find_array(h)
    if not span:
        return {"html": cfg["html"], "skipped": "no const DATA array"}
    start, end = span
    data = json.loads(h[start:end + 1])
    idx = load_csv_index(cfg)

    flipped = 0
    unmatched = 0
    for entry in data:
        key = tuple(norm(entry.get(k, "")) for k in cfg["page_key"])
        if key not in idx:
            unmatched += 1
            continue
        code = status_code(idx[key])
        if code is None:
            continue
        if entry.get("status") != code:
            entry["status"] = code
            flipped += 1
        if cfg["note_field"]:
            note = (idx[key] or "").strip()
            if note and entry.get(cfg["note_field"]) != note:
                entry[cfg["note_field"]] = note

    new_json = json.dumps(data, ensure_ascii=False)
    new_h = h[:start] + new_json + h[end + 1:]
    new_h, counter_changes = update_counters(new_h, cfg, data)

    changed = new_h != h
    if changed and not check_only:
        path.write_text(new_h, encoding="utf-8")
    return {
        "html": cfg["html"],
        "entries": len(data),
        "status_flipped": flipped,
        "unmatched": unmatched,
        "counter_changes": counter_changes,
        "written": bool(changed and not check_only),
        "would_change": changed,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only, change nothing")
    args = ap.parse_args()

    print(f"Page status sync as of {TODAY:%d-%b-%Y}" + (" (check only)" if args.check else ""))
    total = 0
    for cfg in DATASETS:
        res = sync(cfg, args.check)
        if "skipped" in res:
            print(f"  skip {res['html']}: {res['skipped']}")
            continue
        total += res["status_flipped"]
        bits = [f"{res['entries']} entries", f"{res['status_flipped']} statuses changed"]
        if res["unmatched"]:
            bits.append(f"{res['unmatched']} unmatched")
        if res["counter_changes"]:
            bits.append("counters: " + ", ".join(res["counter_changes"]))
        if not res["would_change"]:
            bits.append("no change needed")
        print(f"  {res['html']}: " + "; ".join(bits))
    print(f"Total statuses changed on pages: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
