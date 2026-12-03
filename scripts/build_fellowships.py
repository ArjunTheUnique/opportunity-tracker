#!/usr/bin/env python3
"""Build the fellowships dataset (CSV + workbook + finder page) and split it
out of the scholarships list.

Sources:
  - the verified research file (fellowships.json) supplied for this build
  - two fellowship rows migrated out of newspapers/scholarships.csv
    (ICAR JRF/SRF and the National Fellowship for ST students)

Run:  python3 scripts/build_fellowships.py --json /path/to/fellowships.json
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "fellowships"

COLUMNS = [
    "S.No",
    "Fellowship Name",
    "Funder",
    "Funder Type",
    "Level",
    "Discipline / Field",
    "Award / Stipend",
    "Eligibility",
    "Status",
    "Deadline / Next Window",
    "Next Expected Cycle",
    "Official Website",
    "Source(s)",
]

# Rows that move out of scholarships.csv into the fellowships file.
MIGRATE = [
    "ICAR Junior Research Fellowship (JRF) and Senior Research Fellowship (SRF)",
    "National Fellowship and Scholarship for Higher Education of ST Students (formerly Top Class Education for ST Students)",
]

# Scholarships that are really fellowships but are already covered in the
# research file under a fuller name - drop from scholarships, do not re-add.
ALREADY_COVERED = [
    "National Renewable Energy Fellowship Scheme",
]


def load_json(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["fellowships"] if isinstance(data, dict) else data


def read_csv(path: Path) -> tuple[list[dict], list[str]]:
    raw = path.read_bytes()
    enc = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    with path.open(encoding=enc, newline="") as fh:
        r = csv.DictReader(fh)
        return list(r), list(r.fieldnames or [])


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())


def build_rows(research: list[dict], migrated: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for f in research:
        rows.append({
            "Fellowship Name": clean(f["name"]),
            "Funder": clean(f["funder"]),
            "Funder Type": clean(f["funder_type"]),
            "Level": clean(f["level"]),
            "Discipline / Field": clean(f.get("discipline", "")),
            "Award / Stipend": clean(f.get("amount", "")),
            "Eligibility": clean(f.get("eligibility", "")),
            "Status": "Open" if str(f.get("status", "")).lower().startswith("open") else "Closed",
            "Deadline / Next Window": clean(f.get("deadline", "")),
            "Next Expected Cycle": clean(f.get("next_cycle", "")),
            "Official Website": clean(f.get("application_url", "")),
            "Source(s)": "official funder / government portal (verified 03-Dec-2026)",
        })
    for s in migrated:
        rows.append({
            "Fellowship Name": clean(s["Scheme Name"]),
            "Funder": clean(s["Run By"]),
            "Funder Type": "Government",
            "Level": clean(s["Relevant For (Education Background)"]),
            "Discipline / Field": clean(s.get("Caste / Community (if specified)", "")),
            "Award / Stipend": clean(s["Award Amount"]),
            "Eligibility": clean("; ".join(
                x for x in [
                    s.get("Age Limit", "") and f"Age: {s['Age Limit']}",
                    s.get("Income Limit", "") and f"Income: {s['Income Limit']}",
                    s.get("Gender", "") and f"Gender: {s['Gender']}",
                ] if x)),
            "Status": "Open" if s["Status"].lower().startswith("open") else "Closed",
            "Deadline / Next Window": clean(s["Deadline / Window (2026)"]),
            "Next Expected Cycle": clean(s.get("Cycle", "")),
            "Official Website": clean(s["Official Website"]),
            "Source(s)": clean(s.get("Source(s)", "")),
        })
    # stable, readable order: funder type, then open first, then name
    order = {"Government": 0, "NGO": 1, "Multinational": 2}
    rows.sort(key=lambda r: (order.get(r["Funder Type"], 3), r["Status"] != "Open", r["Fellowship Name"].lower()))
    for i, r in enumerate(rows, 1):
        r["S.No"] = i
    return rows


def write_xlsx(rows: list[dict], path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Fellowships"
    head_fill = PatternFill("solid", fgColor="087F9E")
    head_font = Font(color="FFFFFF", bold=True, size=10)
    ws.append(COLUMNS)
    for c in range(1, len(COLUMNS) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill, cell.font = head_fill, head_font
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    widths = [6, 46, 34, 14, 18, 30, 44, 52, 10, 34, 28, 40, 34]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for r in rows:
        ws.append([r[c] for c in COLUMNS])
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{ws.max_row}"

    ov = wb.create_sheet("Overview", 0)
    open_n = sum(1 for r in rows if r["Status"] == "Open")
    gov = sum(1 for r in rows if r["Funder Type"] == "Government")
    ngo = sum(1 for r in rows if r["Funder Type"] == "NGO")
    multi = sum(1 for r in rows if r["Funder Type"] == "Multinational")
    ov["A1"] = "Fellowships — government, NGO and multinational"
    ov["A1"].font = Font(bold=True, size=14)
    ov["A3"], ov["B3"] = "Fellowships listed", len(rows)
    ov["A4"], ov["B4"] = "Open now (3 Dec 2026)", open_n
    ov["A5"], ov["B5"] = "Government", gov
    ov["A6"], ov["B6"] = "NGO / foundation / trust", ngo
    ov["A7"], ov["B7"] = "Multinational / corporate / foreign", multi
    ov["A9"] = (
        "A fellowship here is either a stipend-bearing research or training programme "
        "(JRF/SRF, post-doctoral, young-professional) or a named fellowship funding study or "
        "research, Indian or international. Plain fee-waiver scholarships stay in "
        "newspapers/scholarships.csv. Loan scholarships are repayable and are marked as such "
        "in the Award column. Deadlines and amounts change - always confirm on the official link."
    )
    ov["A9"].alignment = Alignment(wrap_text=True, vertical="top")
    ov.merge_cells("A9:B9")
    ov.row_dimensions[9].height = 90
    ov.column_dimensions["A"].width = 34
    ov.column_dimensions["B"].width = 90
    wb.save(path)


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Fellowships Finder - Government, NGO &amp; Multinational</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#f5f2ec;--surface:#fff;--surface2:#faf8f4;--border:rgba(28,43,51,.12);--border-strong:rgba(28,43,51,.2);
--text:#1c2b33;--dim:#5b6b74;--faint:#8a979e;--teal:#087f9e;--green:#1a7f4b;--green-bg:rgba(26,127,75,.1);
--amber:#a05f03;--amber-bg:rgba(160,95,3,.1);--red:#a13434;--red-bg:rgba(161,52,52,.1);--plum:#7a3b5e;--plum-bg:rgba(122,59,94,.1)}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'IBM Plex Sans',Segoe UI,sans-serif;background:var(--bg);color:var(--text);
background-image:radial-gradient(rgba(28,43,51,.045) 1px,transparent 1px);background-size:22px 22px;-webkit-font-smoothing:antialiased}
.wrap{max-width:1080px;margin:0 auto;padding:28px 20px 80px}
header.hero{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:24px 26px}
.hero h1{font-size:25px;font-weight:700;letter-spacing:-.3px}
.hero .sub{color:var(--dim);font-size:13.5px;margin-top:8px;line-height:1.55;max-width:760px}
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
border-radius:8px;background:var(--surface2);color:var(--text);min-width:170px}
input[type=text]{min-width:260px;flex:1}
.chips{display:flex;gap:7px;flex-wrap:wrap;margin-top:12px}
.chip{font-size:12px;padding:6px 12px;border-radius:999px;border:1px solid var(--border-strong);background:var(--surface2);
color:var(--dim);cursor:pointer;user-select:none}
.chip[aria-pressed=true]{background:var(--teal);border-color:var(--teal);color:#fff}
.count{font-family:'IBM Plex Mono',monospace;font-size:12px;color:var(--dim);margin:16px 0 4px}
.card{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:16px 18px;margin-bottom:11px}
.card h3{font-size:15.5px;font-weight:600;line-height:1.35}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 10px}
.tag{font-family:'IBM Plex Mono',monospace;font-size:10px;font-weight:600;letter-spacing:.5px;text-transform:uppercase;
padding:3px 8px;border-radius:999px}
.t-gov{background:var(--amber-bg);color:var(--amber)}
.t-ngo{background:var(--plum-bg);color:var(--plum)}
.t-multi{background:rgba(29,93,140,.1);color:#1d5d8c}
.t-open{background:var(--green-bg);color:var(--green)}
.t-closed{background:var(--red-bg);color:var(--red)}
.t-lvl{background:rgba(28,43,51,.07);color:var(--dim)}
dl{display:grid;grid-template-columns:132px 1fr;gap:5px 12px;font-size:12.8px;line-height:1.5}
dt{color:var(--faint);font-size:11.5px;text-transform:uppercase;letter-spacing:.3px;padding-top:2px}
dd{color:var(--dim)}
dd b{color:var(--text);font-weight:600}
a.apply{display:inline-block;margin-top:11px;font-size:12.5px;font-weight:600;color:var(--teal);text-decoration:none}
a.apply:hover{text-decoration:underline}
.empty{padding:30px;text-align:center;color:var(--faint);font-size:13px}
.note{font-size:11.8px;color:var(--faint);line-height:1.6;margin-top:26px;border-top:1px solid var(--border);padding-top:15px}
.note a{color:var(--teal)}
@media(max-width:640px){.wrap{padding:18px 14px 60px}.hero{padding:18px}dl{grid-template-columns:1fr}dt{padding-top:8px}input[type=text]{min-width:100%}}
</style>
</head>
<body>
<div class="wrap">
<header class="hero">
  <h1>Fellowships Finder</h1>
  <div class="sub">Fellowships open to Indian students and researchers — stipend-bearing research and training programmes (JRF/SRF, post-doctoral, young professional) and named fellowships that fund study or research, in India and abroad. Every row carries its funder type, so government, NGO and multinational schemes are separable.</div>
  <div class="meta">Status checked 3 December 2026 · deadlines and amounts change, always confirm on the official link</div>
  <div class="statline">
    <div class="stat"><b>__TOTAL__</b><span>Fellowships</span></div>
    <div class="stat"><b>__OPEN__</b><span>Open now</span></div>
    <div class="stat"><b>__GOV__</b><span>Government</span></div>
    <div class="stat"><b>__NGO__</b><span>NGO / trust</span></div>
    <div class="stat"><b>__MULTI__</b><span>Multinational</span></div>
  </div>
</header>

<div class="panel">
  <h2>Filters</h2>
  <div class="row">
    <div class="fld"><label for="ft">Funder type</label>
      <select id="ft"><option value="">All funder types</option><option>Government</option><option>NGO</option><option>Multinational</option></select></div>
    <div class="fld"><label for="st">Status</label>
      <select id="st"><option value="">Open and closed</option><option value="Open">Open now</option><option value="Closed">Closed</option></select></div>
    <div class="fld"><label for="lv">Level</label><select id="lv"><option value="">All levels</option></select></div>
    <div class="fld"><label for="q">Search</label><input type="text" id="q" placeholder="CSIR, PhD, post-doc, Chevening, agriculture…"></div>
  </div>
  <div class="chips" id="chips"></div>
</div>

<div class="count" id="count"></div>
<div id="list"></div>

<div class="note">
  <b>How to read this.</b> "Open now" means applications were open on 3 December 2026; a closed row keeps the last recorded window and, where the funder states one, the next expected cycle — so a closed fellowship is still useful for planning. Loan scholarships (J N Tata, Narotam Sekhsaria, K C Mahindra, Aga Khan half-loan) are repayable and say so in the Award column. Where a funder publishes no figure, the row says so instead of guessing.
  <br><br>This is an information compilation, not an endorsement or personal advice. Apply only on the official portal linked in each row.
</div>
</div>

<script>
const DATA = __DATA__;
const el = id => document.getElementById(id);
const state = {ft:'', st:'', lv:'', q:''};

const levels = [...new Set(DATA.map(d => d.lv))].sort();
for (const l of levels) {
  const o = document.createElement('option');
  o.value = o.textContent = l;
  el('lv').appendChild(o);
}

const quick = [
  {label:'Open now', apply:() => {state.st='Open'; el('st').value='Open';}},
  {label:'Government', apply:() => {state.ft='Government'; el('ft').value='Government';}},
  {label:'NGO / trust', apply:() => {state.ft='NGO'; el('ft').value='NGO';}},
  {label:'Multinational', apply:() => {state.ft='Multinational'; el('ft').value='Multinational';}},
  {label:'PhD', apply:() => {state.q='phd'; el('q').value='phd';}},
  {label:'Post-doc', apply:() => {state.q='post-doc'; el('q').value='post-doc';}},
  {label:'Reset', apply:() => {state.ft=state.st=state.lv=state.q=''; el('ft').value=el('st').value=el('lv').value=el('q').value='';}},
];
const chips = el('chips');
quick.forEach((q, i) => {
  const b = document.createElement('button');
  b.className = 'chip'; b.textContent = q.label; b.setAttribute('aria-pressed','false');
  b.onclick = () => {
    q.apply();
    document.querySelectorAll('.chip').forEach((c, j) => c.setAttribute('aria-pressed', String(j === i)));
    render();
  };
  chips.appendChild(b);
});

function esc(s){return String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
const ftClass = t => t === 'Government' ? 't-gov' : t === 'NGO' ? 't-ngo' : 't-multi';

function matches(d){
  if (state.ft && d.ft !== state.ft) return false;
  if (state.st && d.st !== state.st) return false;
  if (state.lv && d.lv !== state.lv) return false;
  if (state.q) {
    const q = state.q.toLowerCase();
    if (!d.s.includes(q)) return false;
  }
  return true;
}

function render(){
  const rows = DATA.filter(matches);
  const open = rows.filter(d => d.st === 'Open').length;
  el('count').textContent = rows.length + ' of ' + DATA.length + ' fellowships · ' + open + ' open now';
  if (!rows.length) { el('list').innerHTML = '<div class="empty">Nothing matches those filters. Widen the search.</div>'; return; }
  el('list').innerHTML = rows.map(d => `
  <article class="card">
    <h3>${esc(d.n)}</h3>
    <div class="tags">
      <span class="tag ${ftClass(d.ft)}">${esc(d.ft)}</span>
      <span class="tag ${d.st === 'Open' ? 't-open' : 't-closed'}">${d.st === 'Open' ? 'Open now' : 'Closed'}</span>
      <span class="tag t-lvl">${esc(d.lv)}</span>
    </div>
    <dl>
      <dt>Funder</dt><dd>${esc(d.f)}</dd>
      <dt>Award</dt><dd><b>${esc(d.am)}</b></dd>
      <dt>Eligibility</dt><dd>${esc(d.el)}</dd>
      ${d.di ? `<dt>Field</dt><dd>${esc(d.di)}</dd>` : ''}
      <dt>Deadline</dt><dd>${esc(d.dl)}</dd>
      ${d.nc ? `<dt>Next cycle</dt><dd>${esc(d.nc)}</dd>` : ''}
    </dl>
    <a class="apply" href="${esc(d.url)}" target="_blank" rel="noopener">Official page →</a>
  </article>`).join('');
}

['ft','st','lv'].forEach(id => el(id).addEventListener('change', e => {state[id] = e.target.value; render();}));
el('q').addEventListener('input', e => {state.q = e.target.value.trim(); render();});
render();
</script>
</body>
</html>
"""


def write_page(rows: list[dict], path: Path) -> None:
    payload = []
    for r in rows:
        payload.append({
            "n": r["Fellowship Name"],
            "f": r["Funder"],
            "ft": r["Funder Type"],
            "lv": r["Level"],
            "di": r["Discipline / Field"],
            "am": r["Award / Stipend"],
            "el": r["Eligibility"],
            "st": r["Status"],
            "dl": r["Deadline / Next Window"],
            "nc": r["Next Expected Cycle"],
            "url": r["Official Website"],
            "s": " ".join([r["Fellowship Name"], r["Funder"], r["Funder Type"], r["Level"],
                           r["Discipline / Field"], r["Award / Stipend"], r["Eligibility"],
                           r["Deadline / Next Window"], r["Next Expected Cycle"]]).lower(),
        })
    counts = {
        "__TOTAL__": len(rows),
        "__OPEN__": sum(1 for r in rows if r["Status"] == "Open"),
        "__GOV__": sum(1 for r in rows if r["Funder Type"] == "Government"),
        "__NGO__": sum(1 for r in rows if r["Funder Type"] == "NGO"),
        "__MULTI__": sum(1 for r in rows if r["Funder Type"] == "Multinational"),
    }
    html = PAGE.replace("__DATA__", json.dumps(payload, ensure_ascii=False))
    for k, v in counts.items():
        html = html.replace(k, str(v))
    path.write_text(html, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True, help="verified fellowships.json")
    args = ap.parse_args()

    research = load_json(Path(args.json))
    sch_rows, sch_fields = read_csv(ROOT / "newspapers" / "scholarships.csv")

    migrate = [r for r in sch_rows if r["Scheme Name"].strip() in MIGRATE]
    missing = [n for n in MIGRATE if n not in {r["Scheme Name"].strip() for r in sch_rows}]
    if missing:
        raise SystemExit(f"rows to migrate not found in scholarships.csv: {missing}")

    rows = build_rows(research, migrate)
    write_csv(OUT / "fellowships.csv", rows, COLUMNS)
    write_xlsx(rows, OUT / "Fellowships.xlsx")
    write_page(rows, OUT / "Fellowships_Finder.html")

    # remove migrated + already-covered fellowship rows from the scholarships list
    drop = set(MIGRATE) | set(ALREADY_COVERED)
    kept = [r for r in sch_rows if r["Scheme Name"].strip() not in drop]
    for i, r in enumerate(kept, 1):
        r["S.No"] = str(i)
    write_csv(ROOT / "newspapers" / "scholarships.csv", kept, sch_fields)

    print(f"fellowships: {len(rows)} rows ({sum(1 for r in rows if r['Status']=='Open')} open)")
    print(f"migrated from scholarships: {len(migrate)} | dropped as already covered: {len(sch_rows)-len(kept)-len(migrate)}")
    print(f"scholarships: {len(sch_rows)} -> {len(kept)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
