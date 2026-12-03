#!/usr/bin/env python3
"""Build the exam-cycle history and prediction dataset.

Input: verified cycle history (exam -> cycles[] + expected next window + confidence).
Output: CSV, workbook and a prediction page that shows, for every recurring exam,
the last three cycles and when the next one is expected to open.

Run: python3 scripts/build_exam_cycles.py --json /path/to/cycle_history.json
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "exam-cycles"

COLUMNS = [
    "Exam", "Body", "Group", "Level", "Cycle",
    "Notification", "Application Open", "Application Close", "Exam Date",
    "Expected Next Window", "Confidence", "Source URL", "Notes",
]

GROUPS = [
    ("UPSC", ["UPSC"]),
    ("SSC", ["SSC "]),
    ("RRB / Railways", ["RRB "]),
    ("Banking (IBPS/SBI/RBI/NABARD)", ["IBPS", "SBI ", "RBI ", "NABARD"]),
    ("APPSC", ["APPSC"]),
    ("AP police & recruitment", ["AP SLPRB", "AP DSC"]),
    ("AP entrance tests", ["AP EAPCET", "AP ICET", "AP ECET", "AP PGECET", "AP EdCET",
                           "AP LAWCET", "AP POLYCET", "AP PGCET", "AP TET"]),
    ("National entrance tests", ["JEE (Main)", "NEET", "UGC-NET", "CSIR-UGC", "CLAT", "CAT ",
                                 "NMAT", "SNAP", "CUET", "NIFT", "NID ", "CTET", "GATE"]),
    ("Scholarship cycles", ["National Scholarship Portal", "National Means", "PM YASASVI",
                            "AICTE Pragati", "ICAR National Talent"]),
]


def group_of(exam: str) -> str:
    for name, keys in GROUPS:
        for k in keys:
            if exam.startswith(k):
                return name
    return "Other"


def load(path: Path) -> list[dict]:
    d = json.loads(path.read_text(encoding="utf-8"))
    return d["cycles"] if isinstance(d, dict) else d


def flatten(exams: list[dict]) -> list[dict]:
    rows = []
    for e in exams:
        g = group_of(e["exam"])
        for h in e.get("history", []):
            rows.append({
                "Exam": e["exam"],
                "Body": e["body"],
                "Group": g,
                "Level": e["level"],
                "Cycle": h.get("cycle", ""),
                "Notification": h.get("notification", ""),
                "Application Open": h.get("app_open", ""),
                "Application Close": h.get("app_close", ""),
                "Exam Date": h.get("exam_date", ""),
                "Expected Next Window": e["expected_next_window"],
                "Confidence": e["confidence"].title(),
                "Source URL": h.get("source_url", ""),
                "Notes": e.get("notes", ""),
            })
    order = {"High": 0, "Medium": 1, "Low": 2}
    rows.sort(key=lambda r: (order.get(r["Confidence"], 3), r["Group"], r["Exam"], r["Cycle"]))
    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_xlsx(exams: list[dict], rows: list[dict], path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ov = wb.active
    ov.title = "Overview"
    ov["A1"] = "Exam cycles and next expected windows"
    ov["A1"].font = Font(bold=True, size=14)
    from collections import Counter
    conf = Counter(e["confidence"].title() for e in exams)
    ov["A3"], ov["B3"] = "Exams tracked", len(exams)
    ov["A4"], ov["B4"] = "Cycle rows", len(rows)
    ov["A5"], ov["B5"] = "High confidence predictions", conf["High"]
    ov["A6"], ov["B6"] = "Medium confidence", conf["Medium"]
    ov["A7"], ov["B7"] = "Low confidence", conf["Low"]
    ov["A9"] = ("How to read: a high-confidence window is an exam that has opened in the same "
                "fortnight for two or more cycles, or has a published annual calendar. Medium "
                "means the cycle drifted by weeks; low means it is irregular, so treat the window "
                "as a hint only. 'not stated' means the source did not publish that date - it is "
                "never filled in by guessing.")
    ov["A9"].alignment = Alignment(wrap_text=True, vertical="top")
    ov.merge_cells("A9:B9")
    ov.row_dimensions[9].height = 80
    ov.column_dimensions["A"].width = 32
    ov.column_dimensions["B"].width = 90

    pr = wb.create_sheet("Predictions")
    head = ["Exam", "Body", "Level", "Expected Next Window", "Confidence", "Latest Cycle", "Notes"]
    pr.append(head)
    for e in sorted(exams, key=lambda x: ({"high": 0, "medium": 1, "low": 2}.get(x["confidence"], 3), x["exam"])):
        latest = max((h.get("cycle", "") for h in e["history"]), default="")
        pr.append([e["exam"], e["body"], e["level"], e["expected_next_window"],
                   e["confidence"].title(), latest, e.get("notes", "")])
    widths = [46, 34, 18, 62, 12, 12, 70]
    for i, w in enumerate(widths, 1):
        pr.column_dimensions[get_column_letter(i)].width = w

    ch = wb.create_sheet("Cycle history")
    ch.append(COLUMNS)
    for r in rows:
        ch.append([r[c] for c in COLUMNS])
    for i, w in enumerate([46, 32, 26, 16, 10, 13, 15, 15, 13, 62, 11, 52, 60], 1):
        ch.column_dimensions[get_column_letter(i)].width = w

    fill = PatternFill("solid", fgColor="087F9E")
    for ws in (pr, ch):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=1, column=c)
            cell.fill = fill
            cell.font = Font(color="FFFFFF", bold=True, size=10)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
    wb.save(path)


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Exam Cycle Predictions - When the Next Notification Is Due</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#f5f2ec;--surface:#fff;--surface2:#faf8f4;--border:rgba(28,43,51,.12);--border-strong:rgba(28,43,51,.2);
--text:#1c2b33;--dim:#5b6b74;--faint:#8a979e;--teal:#087f9e;--green:#1a7f4b;--green-bg:rgba(26,127,75,.1);
--amber:#a05f03;--amber-bg:rgba(160,95,3,.1);--red:#a13434;--red-bg:rgba(161,52,52,.1);--blue:#1d5d8c}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'IBM Plex Sans',Segoe UI,sans-serif;background:var(--bg);color:var(--text);
background-image:radial-gradient(rgba(28,43,51,.045) 1px,transparent 1px);background-size:22px 22px;-webkit-font-smoothing:antialiased}
.wrap{max-width:1080px;margin:0 auto;padding:28px 20px 80px}
header.hero{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:24px 26px}
.hero h1{font-size:25px;font-weight:700;letter-spacing:-.3px}
.hero .sub{color:var(--dim);font-size:13.5px;margin-top:8px;line-height:1.55;max-width:780px}
.hero .meta{font-family:'IBM Plex Mono',monospace;font-size:11.5px;color:var(--faint);margin-top:10px}
.statline{display:flex;gap:9px;flex-wrap:wrap;margin-top:16px}
.stat{border:1px solid var(--border);border-radius:10px;padding:9px 15px;background:var(--surface2)}
.stat b{display:block;font-size:21px;font-family:'IBM Plex Mono',monospace;font-weight:600}
.stat span{font-size:10.5px;color:var(--dim);letter-spacing:.4px;text-transform:uppercase}
.panel{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:16px 18px;margin-top:18px}
.panel h2{font-size:13px;font-weight:700;letter-spacing:.3px;text-transform:uppercase;color:var(--dim);margin-bottom:12px}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end}
.fld{display:flex;flex-direction:column;gap:5px}
.fld label{font-size:11px;color:var(--faint);text-transform:uppercase;letter-spacing:.4px}
select,input[type=text]{font-family:inherit;font-size:13px;padding:8px 10px;border:1px solid var(--border-strong);
border-radius:8px;background:var(--surface2);color:var(--text);min-width:180px}
input[type=text]{min-width:260px;flex:1}
.count{font-family:'IBM Plex Mono',monospace;font-size:12px;color:var(--dim);margin:16px 0 4px}
.card{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:16px 18px;margin-bottom:11px}
.card h3{font-size:15.5px;font-weight:600;line-height:1.35}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 10px}
.tag{font-family:'IBM Plex Mono',monospace;font-size:10px;font-weight:600;letter-spacing:.5px;text-transform:uppercase;padding:3px 8px;border-radius:999px}
.t-grp{background:rgba(28,43,51,.07);color:var(--dim)}
.t-high{background:var(--green-bg);color:var(--green)}
.t-med{background:var(--amber-bg);color:var(--amber)}
.t-low{background:var(--red-bg);color:var(--red)}
.next{border-left:3px solid var(--teal);background:var(--surface2);padding:9px 12px;border-radius:0 8px 8px 0;margin:10px 0 12px}
.next .lbl{font-family:'IBM Plex Mono',monospace;font-size:10px;letter-spacing:.6px;text-transform:uppercase;color:var(--faint)}
.next p{font-size:13px;color:var(--text);margin-top:3px;line-height:1.5}
table{width:100%;border-collapse:collapse;font-size:12.3px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--border);vertical-align:top}
th{font-size:10.5px;text-transform:uppercase;letter-spacing:.4px;color:var(--faint);font-weight:600}
td{color:var(--dim);font-family:'IBM Plex Mono',monospace;font-size:11.8px}
td.nm{font-family:inherit;font-size:12.3px;color:var(--text)}
a.src{display:inline-block;margin-top:9px;font-size:12px;font-weight:600;color:var(--teal);text-decoration:none}
a.src:hover{text-decoration:underline}
.empty{padding:30px;text-align:center;color:var(--faint);font-size:13px}
.note{font-size:11.8px;color:var(--faint);line-height:1.6;margin-top:26px;border-top:1px solid var(--border);padding-top:15px}
@media(max-width:640px){.wrap{padding:18px 14px 60px}input[type=text]{min-width:100%}td,th{padding:5px 4px}}
</style>
</head>
<body>
<div class="wrap">
<header class="hero">
  <h1>Exam cycle predictions</h1>
  <div class="sub">The last three cycles of every recurring exam and scholarship cycle in the tracker — notification, application window and exam date — with the window each one is expected to open next. Built from official notifications and annual calendars, so a prediction is a pattern you can check, not a guess.</div>
  <div class="meta">Cycle history verified 3 December 2026 &middot; always confirm on the official source linked in each row</div>
  <div class="statline">
    <div class="stat"><b>__EXAMS__</b><span>Exams tracked</span></div>
    <div class="stat"><b>__ROWS__</b><span>Cycle records</span></div>
    <div class="stat"><b>__HIGH__</b><span>High confidence</span></div>
    <div class="stat"><b>__MED__</b><span>Medium</span></div>
    <div class="stat"><b>__LOW__</b><span>Low</span></div>
  </div>
</header>

<div class="panel">
  <h2>Filters</h2>
  <div class="row">
    <div class="fld"><label for="grp">Exam group</label><select id="grp"><option value="">All groups</option></select></div>
    <div class="fld"><label for="cf">Confidence</label><select id="cf"><option value="">Any confidence</option><option>High</option><option>Medium</option><option>Low</option></select></div>
    <div class="fld"><label for="q">Search</label><input type="text" id="q" placeholder="UPSC, Group-II, NTPC, EAPCET, JEE…"></div>
  </div>
</div>

<div class="count" id="count"></div>
<div id="list"></div>

<div class="note">
  <b>Confidence.</b> <b>High</b> — the exam has opened in the same fortnight for two or more cycles, or the body has published an annual calendar with the date. <b>Medium</b> — the cycle moved by several weeks between years, so the window is a band. <b>Low</b> — the exam is irregular (APPSC Group-I, NABARD Grade A, SBI Junior Associate), so treat it as a hint only.
  <br><br>"not stated" means the official source did not publish that date. Nothing here is filled in by guessing. This is a planning aid, not a notification: the notification itself is the only thing that opens an application.
</div>
</div>

<script>
const DATA = __DATA__;
const el = id => document.getElementById(id);
const state = {grp:'', cf:'', q:''};

[...new Set(DATA.map(d => d.g))].sort().forEach(g => {
  const o = document.createElement('option'); o.value = o.textContent = g; el('grp').appendChild(o);
});

function esc(s){return String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
const confClass = c => c === 'High' ? 't-high' : c === 'Medium' ? 't-med' : 't-low';

function render(){
  const rows = DATA.filter(d =>
    (!state.grp || d.g === state.grp) &&
    (!state.cf || d.cf === state.cf) &&
    (!state.q || d.s.includes(state.q.toLowerCase()))
  );
  el('count').textContent = rows.length + ' of ' + DATA.length + ' exams';
  if (!rows.length) { el('list').innerHTML = '<div class="empty">Nothing matches those filters.</div>'; return; }
  el('list').innerHTML = rows.map(d => `
  <article class="card">
    <h3>${esc(d.e)}</h3>
    <div class="tags">
      <span class="tag t-grp">${esc(d.g)}</span>
      <span class="tag ${confClass(d.cf)}">${esc(d.cf)} confidence</span>
    </div>
    <div class="next">
      <div class="lbl">Next expected window</div>
      <p>${esc(d.nx)}</p>
    </div>
    <table>
      <thead><tr><th>Cycle</th><th>Notification</th><th>Apply from</th><th>Apply till</th><th>Exam</th></tr></thead>
      <tbody>
        ${d.h.map(h => `<tr><td class="nm">${esc(h.c)}</td><td>${esc(h.n)}</td><td>${esc(h.o)}</td><td>${esc(h.cl)}</td><td>${esc(h.x)}</td></tr>`).join('')}
      </tbody>
    </table>
    ${d.nt ? `<p style="font-size:12px;color:var(--faint);margin-top:9px;line-height:1.5">${esc(d.nt)}</p>` : ''}
    ${d.u ? `<a class="src" href="${esc(d.u)}" target="_blank" rel="noopener">Official source →</a>` : ''}
  </article>`).join('');
}

el('grp').addEventListener('change', e => {state.grp = e.target.value; render();});
el('cf').addEventListener('change', e => {state.cf = e.target.value; render();});
el('q').addEventListener('input', e => {state.q = e.target.value.trim(); render();});
render();
</script>
</body>
</html>
"""


def write_page(exams: list[dict], path: Path) -> None:
    payload = []
    for e in exams:
        hist = sorted(e.get("history", []), key=lambda h: h.get("cycle", ""))
        latest_url = next((h.get("source_url") for h in reversed(hist) if h.get("source_url")), "")
        payload.append({
            "e": e["exam"],
            "b": e["body"],
            "g": group_of(e["exam"]),
            "cf": e["confidence"].title(),
            "nx": e["expected_next_window"],
            "nt": e.get("notes", ""),
            "u": latest_url,
            "h": [{"c": h.get("cycle", ""), "n": h.get("notification", ""), "o": h.get("app_open", ""),
                   "cl": h.get("app_close", ""), "x": h.get("exam_date", "")} for h in hist],
            "s": " ".join([e["exam"], e["body"], group_of(e["exam"]), e["expected_next_window"]]).lower(),
        })
    payload.sort(key=lambda d: ({"High": 0, "Medium": 1, "Low": 2}.get(d["cf"], 3), d["g"], d["e"]))
    counts = {
        "__EXAMS__": len(payload),
        "__ROWS__": sum(len(p["h"]) for p in payload),
        "__HIGH__": sum(1 for p in payload if p["cf"] == "High"),
        "__MED__": sum(1 for p in payload if p["cf"] == "Medium"),
        "__LOW__": sum(1 for p in payload if p["cf"] == "Low"),
    }
    html = PAGE.replace("__DATA__", json.dumps(payload, ensure_ascii=False))
    for k, v in counts.items():
        html = html.replace(k, str(v))
    path.write_text(html, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    args = ap.parse_args()
    exams = load(Path(args.json))
    rows = flatten(exams)
    write_csv(rows, OUT / "exam-cycles.csv")
    write_xlsx(exams, rows, OUT / "Exam_Cycles.xlsx")
    write_page(exams, OUT / "Exam_Cycles_Predictions.html")
    from collections import Counter
    print(f"exams: {len(exams)} | cycle rows: {len(rows)} | confidence: {dict(Counter(e['confidence'] for e in exams))}")
    print(f"groups: {dict(Counter(group_of(e['exam']) for e in exams))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
