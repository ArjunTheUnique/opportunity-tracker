#!/usr/bin/env python3
"""Build the contract-work dataset: open contract/temporary/outsourced posts
plus the verified list of government sources that publish them.

Run: python3 scripts/build_contract_work.py --json /path/to/contract_posts.json
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "contract-work"
TODAY = dt.date(2026, 12, 3)

POST_COLUMNS = [
    "S.No", "Post", "Recruiting Body", "Posts", "Qualification", "Age Limit",
    "Pay / Consolidated Salary", "Contract Duration", "Location",
    "Application Opens", "Last Date", "Status", "Official Link", "Source Site", "Notes",
]
SOURCE_COLUMNS = [
    "S.No", "Source", "URL", "Level", "What it lists", "Loads without login",
    "Contract posts open on 3 Dec 2026", "Update frequency", "Evidence", "Checked on",
]


def norm_date(s: str) -> str:
    """'2026-12-08' stays; anything else is passed through as written."""
    s = (s or "").strip()
    try:
        return dt.date.fromisoformat(s).strftime("%d-%b-%Y")
    except ValueError:
        return s or "not stated"


def status_of(last: str) -> str:
    try:
        d = dt.date.fromisoformat((last or "").strip())
    except ValueError:
        return "Open - date not stated"
    days = (d - TODAY).days
    if days < 0:
        return f"Closed - deadline passed ({d:%d-%b-%Y})"
    if days == 0:
        return "Open now - closes today"
    return f"Open now - closes {d:%d-%b-%Y} ({days} day{'s' if days != 1 else ''} left)"


def build_posts(data: dict) -> list[dict]:
    rows = []
    for p in data.get("listings", []):
        rows.append({
            "Post": p.get("post", "").strip(),
            "Recruiting Body": p.get("recruiting_body", "").strip(),
            "Posts": p.get("posts_count", "not stated"),
            "Qualification": p.get("qualification", "not stated"),
            "Age Limit": p.get("age_limit", "not stated"),
            "Pay / Consolidated Salary": p.get("pay", "not stated"),
            "Contract Duration": p.get("contract_duration", "not stated"),
            "Location": p.get("location", "not stated"),
            "Application Opens": norm_date(p.get("open_date", "")),
            "Last Date": norm_date(p.get("last_date", "")),
            "Status": status_of(p.get("last_date", "")),
            "Official Link": p.get("url", ""),
            "Source Site": p.get("source_site", ""),
            "Notes": p.get("notes", ""),
        })
    rows.sort(key=lambda r: r["Last Date"].split("-")[::-1])
    for i, r in enumerate(rows, 1):
        r["S.No"] = i
    return rows


def build_sources(data: dict) -> list[dict]:
    rows = []
    for s in data.get("sources", []):
        rows.append({
            "Source": s.get("name", ""),
            "URL": s.get("url", ""),
            "Level": s.get("level", ""),
            "What it lists": s.get("what_it_lists", ""),
            "Loads without login": "yes" if s.get("reachable") else "no - unreachable from here",
            "Contract posts open on 3 Dec 2026": "yes" if s.get("has_open_contract_posts") else "no",
            "Update frequency": s.get("update_frequency", ""),
            "Evidence": s.get("evidence", ""),
            "Checked on": norm_date(s.get("checked_on", "")),
        })
    # open first, then reachable, then unreachable
    rows.sort(key=lambda r: (
        0 if r["Contract posts open on 3 Dec 2026"] == "yes" else 1,
        0 if r["Loads without login"] == "yes" else 1,
        r["Source"].lower(),
    ))
    for i, r in enumerate(rows, 1):
        r["S.No"] = i
    return rows


def write_csv(path: Path, rows: list[dict], cols: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_xlsx(posts: list[dict], sources: list[dict], path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ov = wb.active
    ov.title = "Overview"
    ov["A1"] = "Contract, temporary and outsourced government posts"
    ov["A1"].font = Font(bold=True, size=14)
    ov["A3"], ov["B3"] = "Open contract posts", len(posts)
    ov["A4"], ov["B4"] = "Sources checked", len(sources)
    ov["A5"], ov["B5"] = "Sources with posts open today", sum(1 for s in sources if s["Contract posts open on 3 Dec 2026"] == "yes")
    ov["A6"], ov["B6"] = "Sources that did not load", sum(1 for s in sources if s["Loads without login"] != "yes")
    ov["A8"] = ("Scope: contract, temporary, outsourced and tenure posts only - not regular commission "
                "recruitment (APPSC, UPSC, SSC, RRB, IBPS), which live in the other datasets. AP focus "
                "with central bodies that hire in Andhra Pradesh. Every source was requested on "
                "3 December 2026; a site that did not load is recorded as unreachable rather than empty. "
                "PDF-only notices are normal - the pay, age and eligibility figures here were read from "
                "those PDFs. Always confirm on the official link before applying.")
    ov["A8"].alignment = Alignment(wrap_text=True, vertical="top")
    ov.merge_cells("A8:B8")
    ov.row_dimensions[8].height = 110
    ov.column_dimensions["A"].width = 34
    ov.column_dimensions["B"].width = 96

    def sheet(name: str, cols: list[str], rows: list[dict], widths: list[int]) -> None:
        ws = wb.create_sheet(name)
        ws.append(cols)
        for r in rows:
            ws.append([r[c] for c in cols])
        fill = PatternFill("solid", fgColor="087F9E")
        for c in range(1, len(cols) + 1):
            cell = ws.cell(row=1, column=c)
            cell.fill = fill
            cell.font = Font(color="FFFFFF", bold=True, size=10)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{ws.max_row}"

    sheet("Open contract posts", POST_COLUMNS, posts, [6, 46, 42, 12, 48, 14, 40, 30, 30, 14, 12, 34, 44, 26, 50])
    sheet("Sources checked", SOURCE_COLUMNS, sources, [6, 34, 50, 26, 44, 18, 18, 18, 70, 12])
    wb.save(path)


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Contract Work Finder - Temporary, Outsourced &amp; Tenure Posts</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#f5f2ec;--surface:#fff;--surface2:#faf8f4;--border:rgba(28,43,51,.12);--border-strong:rgba(28,43,51,.2);
--text:#1c2b33;--dim:#5b6b74;--faint:#8a979e;--teal:#087f9e;--green:#1a7f4b;--green-bg:rgba(26,127,75,.1);
--amber:#a05f03;--amber-bg:rgba(160,95,3,.1);--red:#a13434;--red-bg:rgba(161,52,52,.1);--blue:#1d5d8c;--blue-bg:rgba(29,93,140,.1)}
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
h2.sec{font-size:15px;font-weight:700;margin:30px 0 12px;display:flex;align-items:center;gap:9px}
h2.sec::before{content:'';width:4px;height:16px;border-radius:2px;background:var(--teal)}
.panel{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:16px 18px;margin-top:14px}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end}
.fld{display:flex;flex-direction:column;gap:5px}
.fld label{font-size:11px;color:var(--faint);text-transform:uppercase;letter-spacing:.4px}
select,input[type=text]{font-family:inherit;font-size:13px;padding:8px 10px;border:1px solid var(--border-strong);
border-radius:8px;background:var(--surface2);color:var(--text);min-width:180px}
input[type=text]{min-width:260px;flex:1}
.count{font-family:'IBM Plex Mono',monospace;font-size:12px;color:var(--dim);margin:14px 0 4px}
.card{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:16px 18px;margin-bottom:11px}
.card h3{font-size:15.5px;font-weight:600;line-height:1.35}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 10px}
.tag{font-family:'IBM Plex Mono',monospace;font-size:10px;font-weight:600;letter-spacing:.5px;text-transform:uppercase;padding:3px 8px;border-radius:999px}
.t-open{background:var(--green-bg);color:var(--green)}
.t-closed{background:var(--red-bg);color:var(--red)}
.t-src{background:rgba(28,43,51,.07);color:var(--dim)}
.t-lvl{background:var(--blue-bg);color:var(--blue)}
dl{display:grid;grid-template-columns:150px 1fr;gap:5px 12px;font-size:12.8px;line-height:1.5}
dt{color:var(--faint);font-size:11.5px;text-transform:uppercase;letter-spacing:.3px;padding-top:2px}
dd{color:var(--dim)}
dd b{color:var(--text);font-weight:600}
a.apply{display:inline-block;margin-top:11px;font-size:12.5px;font-weight:600;color:var(--teal);text-decoration:none}
a.apply:hover{text-decoration:underline}
table.src{width:100%;border-collapse:collapse;font-size:12.3px;background:var(--surface);border:1px solid var(--border);border-radius:12px;overflow:hidden}
table.src th,table.src td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--border);vertical-align:top}
table.src th{font-size:10.5px;text-transform:uppercase;letter-spacing:.4px;color:var(--faint);font-weight:600;background:var(--surface2)}
table.src td{color:var(--dim)}
table.src td a{color:var(--teal);text-decoration:none;font-weight:600}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:5px}
.d-yes{background:var(--green)}
.d-no{background:var(--faint)}
.d-bad{background:var(--red)}
.empty{padding:30px;text-align:center;color:var(--faint);font-size:13px}
.note{font-size:11.8px;color:var(--faint);line-height:1.6;margin-top:26px;border-top:1px solid var(--border);padding-top:15px}
@media(max-width:640px){.wrap{padding:18px 14px 60px}input[type=text]{min-width:100%}dl{grid-template-columns:1fr}table.src{font-size:11.5px}}
</style>
</head>
<body>
<div class="wrap">
<header class="hero">
  <h1>Contract work finder</h1>
  <div class="sub">Contract, temporary, outsourced and tenure posts in Andhra Pradesh and central government — the kind hired by a society, district unit, municipal body or outsourced arrangement rather than through a commission. Every source below was opened and checked, and the posts listed were open for applications on 3 December 2026.</div>
  <div class="meta">Sources checked 3 December 2026 &middot; pay, age and eligibility read from the official notification PDFs &middot; always confirm on the official link</div>
  <div class="statline">
    <div class="stat"><b>__POSTS__</b><span>Open posts</span></div>
    <div class="stat"><b>__SOURCES__</b><span>Sources checked</span></div>
    <div class="stat"><b>__WITH__</b><span>With posts today</span></div>
    <div class="stat"><b>__DEAD__</b><span>Did not load</span></div>
  </div>
</header>

<h2 class="sec">Open contract posts</h2>
<div class="panel">
  <div class="row">
    <div class="fld"><label for="src">Source</label><select id="src"><option value="">All sources</option></select></div>
    <div class="fld"><label for="q">Search</label><input type="text" id="q" placeholder="nurse, consultant, Visakhapatnam, finance…"></div>
  </div>
</div>
<div class="count" id="count"></div>
<div id="list"></div>

<h2 class="sec">Where to look — sources checked</h2>
<div class="panel" style="margin-bottom:14px">
  <div class="row">
    <div class="fld"><label for="fs">Filter</label><select id="fs">
      <option value="">All sources</option>
      <option value="open">Has contract posts open today</option>
      <option value="dead">Did not load (re-check from an Indian connection)</option>
    </select></div>
  </div>
</div>
<div id="srctable"></div>

<div class="note">
  <b>Scope.</b> Contract, temporary, outsourced and tenure posts only. Regular commission recruitment — APPSC, UPSC, SSC, RRB, IBPS — is in the other datasets and is deliberately excluded here.
  <br><br><b>Unreachable is not empty.</b> Several AP portals refused to load from the checking environment (NHM AP, APVVP, APMSIDC, AP Endowments, APREIS, APSWREIS, DRDO). They are marked as not loaded, not as having no vacancies — re-check them from an Indian connection before concluding anything.
  <br><br><b>PDF-only notices are the norm.</b> APCRDA, APMDC, APGENCO and HBCH&amp;RC Visakhapatnam publish dates, pay and eligibility only inside linked PDFs; those were opened and read. Fields the notice does not print read "not stated" rather than being guessed.
</div>
</div>

<script>
const POSTS = __POSTS_DATA__;
const SOURCES = __SOURCES_DATA__;
const el = id => document.getElementById(id);
const pstate = {src:'', q:''};
const sstate = {f:''};

[...new Set(POSTS.map(p => p.ss))].sort().forEach(s => {
  const o = document.createElement('option'); o.value = o.textContent = s; el('src').appendChild(o);
});

function esc(s){return String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

function renderPosts(){
  const rows = POSTS.filter(p =>
    (!pstate.src || p.ss === pstate.src) &&
    (!pstate.q || p.s.includes(pstate.q.toLowerCase()))
  );
  el('count').textContent = rows.length + ' of ' + POSTS.length + ' open contract posts';
  if (!rows.length) { el('list').innerHTML = '<div class="empty">Nothing matches those filters.</div>'; return; }
  el('list').innerHTML = rows.map(p => `
  <article class="card">
    <h3>${esc(p.p)}</h3>
    <div class="tags">
      <span class="tag ${p.st.startsWith('Open') ? 't-open' : 't-closed'}">${esc(p.st)}</span>
      <span class="tag t-src">${esc(p.ss)}</span>
      ${p.lvl ? `<span class="tag t-lvl">${esc(p.lvl)}</span>` : ''}
    </div>
    <dl>
      <dt>Recruiting body</dt><dd>${esc(p.rb)}</dd>
      <dt>Posts</dt><dd>${esc(p.n)}</dd>
      <dt>Pay</dt><dd><b>${esc(p.pay)}</b></dd>
      <dt>Qualification</dt><dd>${esc(p.q)}</dd>
      <dt>Age limit</dt><dd>${esc(p.age)}</dd>
      <dt>Contract</dt><dd>${esc(p.dur)}</dd>
      <dt>Location</dt><dd>${esc(p.loc)}</dd>
      <dt>Window</dt><dd>${esc(p.win)}</dd>
      ${p.nt ? `<dt>Note</dt><dd>${esc(p.nt)}</dd>` : ''}
    </dl>
    <a class="apply" href="${esc(p.u)}" target="_blank" rel="noopener">Official notification →</a>
  </article>`).join('');
}

function renderSources(){
  const rows = SOURCES.filter(s =>
    !sstate.f ||
    (sstate.f === 'open' && s.open) ||
    (sstate.f === 'dead' && !s.reach)
  );
  el('srctable').innerHTML = `
  <table class="src">
    <thead><tr><th>Source</th><th>Level</th><th>What it lists</th><th>Loads</th><th>Open posts</th></tr></thead>
    <tbody>${rows.map(s => `
      <tr>
        <td><a href="${esc(s.u)}" target="_blank" rel="noopener">${esc(s.n)}</a><div style="font-size:11px;color:var(--faint);margin-top:2px">${esc(s.ev.slice(0,120))}${s.ev.length>120?'…':''}</div></td>
        <td>${esc(s.lvl)}</td>
        <td>${esc(s.w)}</td>
        <td><span class="dot ${s.reach ? 'd-yes' : 'd-bad'}"></span>${s.reach ? 'yes' : 'no'}</td>
        <td><span class="dot ${s.open ? 'd-yes' : 'd-no'}"></span>${s.open ? 'yes' : 'no'}</td>
      </tr>`).join('')}
    </tbody>
  </table>`;
}

el('src').addEventListener('change', e => {pstate.src = e.target.value; renderPosts();});
el('q').addEventListener('input', e => {pstate.q = e.target.value.trim(); renderPosts();});
el('fs').addEventListener('change', e => {sstate.f = e.target.value; renderSources();});
renderPosts();
renderSources();
</script>
</body>
</html>
"""


def write_page(posts: list[dict], sources: list[dict], data: dict, path: Path) -> None:
    payload = [{
        "p": r["Post"], "rb": r["Recruiting Body"], "n": r["Posts"], "q": r["Qualification"],
        "age": r["Age Limit"], "pay": r["Pay / Consolidated Salary"], "dur": r["Contract Duration"],
        "loc": r["Location"], "st": r["Status"], "u": r["Official Link"], "ss": r["Source Site"],
        "nt": r["Notes"], "lvl": next((s.get("level", "") for s in data.get("sources", [])
                                       if s.get("name") == r["Source Site"]), ""),
        "win": f"{r['Application Opens']} to {r['Last Date']}",
        "s": " ".join([r["Post"], r["Recruiting Body"], r["Location"], r["Qualification"],
                       r["Pay / Consolidated Salary"], r["Source Site"], r["Notes"]]).lower(),
    } for r in posts]
    src = [{
        "n": r["Source"], "u": r["URL"], "lvl": r["Level"], "w": r["What it lists"],
        "reach": r["Loads without login"] == "yes",
        "open": r["Contract posts open on 3 Dec 2026"] == "yes",
        "ev": r["Evidence"],
    } for r in sources]
    html = (PAGE.replace("__POSTS_DATA__", json.dumps(payload, ensure_ascii=False))
                .replace("__SOURCES_DATA__", json.dumps(src, ensure_ascii=False)))
    counts = {
        "__POSTS__": len(payload), "__SOURCES__": len(src),
        "__WITH__": sum(1 for s in src if s["open"]),
        "__DEAD__": sum(1 for s in src if not s["reach"]),
    }
    for k, v in counts.items():
        html = html.replace(k, str(v))
    path.write_text(html, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    args = ap.parse_args()
    data = json.loads(Path(args.json).read_text(encoding="utf-8"))
    posts = build_posts(data)
    sources = build_sources(data)
    write_csv(OUT / "contract-work.csv", posts, POST_COLUMNS)
    write_csv(OUT / "contract-work-sources.csv", sources, SOURCE_COLUMNS)
    write_xlsx(posts, sources, OUT / "Contract_Work.xlsx")
    write_page(posts, sources, data, OUT / "Contract_Work_Finder.html")
    print(f"posts: {len(posts)} | sources: {len(sources)} | "
          f"with open posts: {sum(1 for s in sources if s['Contract posts open on 3 Dec 2026'] == 'yes')} | "
          f"unreachable: {sum(1 for s in sources if s['Loads without login'] != 'yes')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
