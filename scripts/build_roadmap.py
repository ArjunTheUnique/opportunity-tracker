#!/usr/bin/env python3
"""Build the personal career roadmap page and shortlist CSV.

Profile this was built for: 31 years old, MTech Mechanical, 1-3 years of
post-qualification experience, open category, target about Rs 1 lakh a month,
government / PSU route, India or abroad.

Run from the repository root:  python scripts/build_roadmap.py
"""
import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "personal-roadmap")

# ---------------------------------------------------------------- shortlist
# max_age = upper age limit for the open category, exactly as the notice states
# relax   = "std" (OBC +3, SC/ST +5) or "all5" (every reserved category +5)
# ref     = the date the notice reckons age on
ROLES = [
    dict(
        lane="State PSC - engineering",
        role="Assistant Executive Engineer (Mechanical)",
        org="APPSC - Andhra Pradesh",
        route="Written exam (engineering subject + general studies)",
        max_age=44, relax="all5", ref="2027-07-01", exp=0,
        pay="Rs 57,100 - 1,47,760 (AP RPS 2022)",
        monthly="approx Rs 85,000 - 1,00,000 gross",
        window="2027 cycle expected. The 2026 window (503 posts, incl. 21 AEE Mechanical in Water Resources) closed 22 Nov 2026",
        status="Watch - next cycle",
        source="https://psc.ap.gov.in",
    ),
    dict(
        lane="State PSC - engineering",
        role="Assistant Executive Engineer (Mechanical / Electrical / Civil)",
        org="TGPSC - Telangana",
        route="Written exam",
        max_age=44, relax="all5", ref="2027-07-01", exp=0,
        pay="Rs 54,220 - 1,33,630 (TG RPS)",
        monthly="approx Rs 80,000 - 95,000 gross",
        window="2026 cycle (290 posts) closed July 2026, exams Oct 2026. Next cycle expected 2027",
        status="Watch - next cycle",
        source="https://www.tgpsc.gov.in",
    ),
    dict(
        lane="State PSC - general",
        role="Deputy Collector, Commercial Tax Officer, Group-I / Group-II",
        org="APPSC and TGPSC",
        route="Group-I: prelims + mains + interview",
        max_age=42, relax="all5", ref="2027-07-01", exp=0,
        pay="Level 10 - 11 (Rs 56,100 - 67,700 basic)",
        monthly="approx Rs 90,000 - 1,15,000 gross",
        window="APPSC Group-II 37/2026 (686 posts) closed 30 Nov 2026. Group-I and Group-II next cycles expected 2027",
        status="Watch - next cycle",
        source="https://psc.ap.gov.in",
    ),
    dict(
        lane="UPSC",
        role="Civil Services 2027 (IAS / IPS / IRS / IFS)",
        org="Union Public Service Commission",
        route="Prelims 23 May 2027, mains from 20 Aug 2027",
        max_age=32, relax="std", ref="2027-08-01", exp=0,
        pay="Level 10 onwards (Rs 56,100 basic plus allowances)",
        monthly="approx Rs 95,000 - 1,15,000 gross at entry",
        window="Notification 13 Jan 2027, apply by 2 Feb 2027. Age limit 32 as on 1 Aug 2027, so you must be born on or after 2 Aug 1995",
        status="One attempt - verify your date of birth",
        source="https://upsc.gov.in/uploads/2026/06/Calendar-Year-2027-Engl-200526.pdf",
    ),
    dict(
        lane="PSU - experienced / lateral",
        role="Executive, E3 grade (Deputy Manager)",
        org="NLC India Limited, Advt 11/2026",
        route="Shortlist on qualification + experience, then interview",
        max_age=32, relax="std", ref="2026-11-01", exp=3,
        pay="Rs 60,000 - 1,80,000 (CTC about Rs 17.4 lakh a year)",
        monthly="approx Rs 1,45,000 CTC",
        window="OPEN NOW - 145 posts across 25 posts from E2 to E7. Registration closes 19 Dec 2026, final submission 22 Dec 2026",
        status="Open now - check the post-wise discipline and experience",
        source="https://www.nlcindia.in",
    ),
    dict(
        lane="PSU - experienced / lateral",
        role="Senior Engineer (Mechanical), E-2, fixed tenure",
        org="Solar Energy Corporation of India (SECI)",
        route="Shortlist on experience, then interview",
        max_age=33, relax="std", ref="2026-09-01", exp=1,
        pay="Rs 9.9 - 11.7 lakh a year",
        monthly="approx Rs 83,000 - 97,000",
        window="2026 round closed Aug-Sep 2026. Recurs roughly yearly and takes 1 year of post-qualification experience",
        status="Watch - recurs",
        source="https://www.seci.co.in",
    ),
    dict(
        lane="PSU - experienced / lateral",
        role="Senior Engineer E-III, fixed tenure (Mechanical)",
        org="Bharat Electronics Limited (BEL)",
        route="Shortlist on experience, then interview",
        max_age=35, relax="std", ref="2026-06-01", exp=4,
        pay="Rs 50,000 - 1,60,000",
        monthly="approx Rs 1,20,000 CTC",
        window="Unit-wise adverts through the year (Panchkula, Ghaziabad, Bengaluru, Hyderabad). Needs 4 years of post-qualification experience",
        status="Watch - rolling",
        source="https://bel-india.in",
    ),
    dict(
        lane="PSU - experienced / lateral",
        role="Engineer (Contracts and Materials), E-2",
        org="NTPC Limited",
        route="Shortlist on experience, then interview",
        max_age=32, relax="std", ref="2026-05-25", exp=4,
        pay="Rs 50,000 - 1,60,000 IDA",
        monthly="approx Rs 1,20,000 CTC",
        window="Advt 06B/26 closed May 2026. Needs 4 years of executive experience, 2 of them in contracts or procurement",
        status="Watch - recurs",
        source="https://careers.ntpc.co.in",
    ),
    dict(
        lane="PSU - experienced / lateral",
        role="Technical Officer / experienced engineer",
        org="BPCL",
        route="Shortlist on experience, then interview",
        max_age=34, relax="std", ref="2026-04-01", exp=3,
        pay="E-grade IDA scale",
        monthly="approx Rs 1,00,000 - 1,30,000",
        window="2026 experienced-professionals round closed. Recurs through the year",
        status="Watch - recurs",
        source="https://www.bharatpetroleum.in/en/careers",
    ),
    dict(
        lane="Railways",
        role="Junior Engineer (Mechanical), Level 6",
        org="Railway Recruitment Boards, CEN 04/2026",
        route="CBT 1 + CBT 2 + document verification",
        max_age=33, relax="std", ref="2027-01-01", exp=0,
        pay="Level 6, Rs 35,400 basic",
        monthly="approx Rs 55,000 - 65,000 gross",
        window="CEN 04/2026 (3,993 posts, later revised to 4,487) closed Sept 2026, CBT dates running now. Next CEN expected 2027-28",
        status="Watch - next cycle. Pay is below your target",
        source="https://www.rrbapply.gov.in",
    ),
    dict(
        lane="Entry-level PSU - age-barred",
        role="Trainee Engineer (Mechanical), E-2",
        org="NHPC Limited",
        route="GATE 2025 or 2026 score, then GD and interview",
        max_age=30, relax="std", ref="2026-12-26", exp=0,
        pay="Rs 50,000 - 1,60,000 IDA",
        monthly="approx Rs 1,20,000 CTC",
        window="205 posts (53 mechanical) open until 26 Dec 2026, but the age cap is 30 on 26 Dec 2026",
        status="Closed to you on age",
        source="https://www.nhpcindia.com",
    ),
    dict(
        lane="Entry-level PSU - age-barred",
        role="Engineer Trainee (Mechanical)",
        org="BHEL",
        route="Computer-based test, then interview",
        max_age=27, relax="std", ref="2026-11-01", exp=0,
        pay="E-1 / E-2 IDA scale",
        monthly="approx Rs 85,000 - 1,00,000",
        window="200 posts (80 mechanical) open until 28 Dec 2026. Cap is 27 years, or 29 for a two-year full-time postgraduate degree, so an MTech gets you to 29 and no further",
        status="Closed to you on age",
        source="https://careers.bhel.in",
    ),
    dict(
        lane="Abroad",
        role="Mechanical engineer, EPC / O and M contractor",
        org="Gulf EPC and operator contractors (Saudi Arabia, UAE, Qatar, Oman)",
        route="Direct applications and agencies; degree attestation needed",
        max_age=99, relax="none", ref="2027-01-01", exp=3,
        pay="Tax-free salary in local currency",
        monthly="approx Rs 1.5 - 2.5 lakh equivalent at 3-5 years experience",
        window="Rolling. Not a government route - this replaces the PSU goal rather than adding to it",
        status="Alternative, not a PSU lane",
        source="",
    ),
]

AGE_WALL = [
    ("UPSC ESE / IES (engineering services)", "30", "Closed. Notification 16 Sep 2026, prelims 31 Jan 2027; upper age 30 on 1 Jan 2027"),
    ("ISRO Scientist / Engineer SC (GATE route)", "28", "Closed. Cap 28 on 17 Aug 2026, GATE 2025 or 2026 score"),
    ("BHEL Engineer Trainee", "27 (29 with 2-year PG)", "Closed. MTech buys two years and stops at 29"),
    ("NTPC Executive Trainee (GATE)", "27", "Closed"),
    ("GAIL Executive Trainee (GATE 2027)", "26", "Closed. Also open only to 2026 graduates and 2026-27 final-year students"),
    ("NPCIL Executive Trainee", "26", "Closed on age, though it does accept GATE 2025, 2026 or 2027"),
    ("NHPC Trainee Engineer", "30", "Closed"),
    ("NLC India GET / E-1 and E-2", "30", "Closed at E-1 and E-2; the E-3 grade at 32 is the door that stays open"),
    ("DRDO Scientist B", "28", "Closed"),
    ("SSC Junior Engineer", "30 (32 for CPWD and DG Lighthouses)", "Mostly closed; the two 32-year posts are the only window"),
    ("Coal India Management Trainee", "30", "Closed, and the 2027 round is mining only"),
    ("RRB Junior Engineer", "33", "OPEN - the only central entry-level route that still takes you"),
    ("UPSC Civil Services", "32", "OPEN for one cycle if you were born on or after 2 Aug 1995"),
    ("APPSC Assistant Executive Engineer", "44", "OPEN - the strongest fit"),
    ("TGPSC Assistant Executive Engineer", "44", "OPEN"),
    ("PSU experienced / lateral posts (E2 to E4)", "32 to 36", "OPEN - the lane that actually pays Rs 1 lakh or more"),
]

PAY_LADDER = [
    ("Level 6 (RRB JE)", "Rs 35,400", "approx Rs 55,000 - 65,000", "Below your target"),
    ("Level 7", "Rs 44,900", "approx Rs 70,000 - 80,000", "Below your target"),
    ("Level 10 (AEE, Scientist SC, IAS entry)", "Rs 56,100", "approx Rs 85,000 - 1,00,000", "At or just under target"),
    ("Level 11", "Rs 67,700", "approx Rs 1,05,000 - 1,20,000", "Meets the target"),
    ("PSU E-2 (IDA)", "Rs 50,000 - 1,60,000", "CTC about Rs 14.5 lakh a year", "Meets the target"),
    ("PSU E-3 (IDA)", "Rs 60,000 - 1,80,000", "CTC about Rs 17.4 lakh a year", "Clears the target"),
]

CALENDAR = [
    ("Dec 2026", "NLC India Advt 11/2026 closes 19 Dec (registration), 22 Dec (final submission) - the one window open to you today. NHPC closes 26 Dec and BHEL 28 Dec, both age-barred."),
    ("Jan 2027", "UPSC CSE 2027 notification on 13 Jan; GATE 2027 city slip on 4 Jan; GATE 2027 admit card due this month."),
    ("Feb 2027", "CSE 2027 applications close 2 Feb. GATE 2027 runs 6, 7, 13, 14, 20 and 21 Feb. GAIL opens its ET window on 17 Feb - not for you on age, but watch what other PSUs publish."),
    ("Mar 2027", "GATE 2027 result on 19 Mar. PSU executive-trainee applications follow, almost all capped at 26 to 30."),
    ("Apr - Jun 2027", "The state season. APPSC and TGPSC engineering notifications and Group-I / Group-II prelims usually land in this window; CSE Prelims on 23 May."),
    ("Jul - Sep 2027", "GATE 2028 registration opens around Aug-Sep. SSC JE 2027 notification around Sep (only the 32-year posts). State AEE written exams."),
    ("Oct - Dec 2027", "APPSC AEE window, which ran 2 to 22 Nov in 2026, recurs here. PSU lateral rounds for E2 to E4 with 3 to 4 years experience."),
]

ACTIONS = [
    ("Settle the age question first", "Your exact date of birth decides three of these lanes. If you were born on or after 2 Aug 1995 you have one Civil Services attempt in 2027. Every notice fixes its own cut-off date, so check the date of birth printed in each one, not the age in years."),
    ("Decide on NLC by 19 December", "Advt 11/2026 is the only PSU window open to you this month and the E-3 grade clears your pay target comfortably. Open the notice, find the mechanical posts, and check the post-qualification experience each one asks for before you pay the Rs 854 fee."),
    ("Start APPSC AEE preparation now, not in April", "It is a written exam with its own syllabus, not a GATE score. The 2026 round carried 503 posts including 21 AEE (Mechanical) in Water Resources, and the paper rewards steady preparation over six months."),
    ("Fix your paper trail", "Mark sheets showing 60 or 65 percent, the MTech certificate, and experience letters with exact joining and relieving dates. Every PSU lateral advert asks for these as on a stated crucial date, and a missing relieving letter fails verification."),
    ("Treat experience as the unlock", "You are at 1 to 3 years. The E-3 and E-4 lateral posts that pay Rs 1.2 to 1.7 lakh a year ask for 3 to 4 years. Every year you add opens a wider set of doors than any single exam will."),
]


# Hard closing dates for the windows that carry one. Empty means no single date.
CLOSE_BY_ROLE = {
    "Executive, E3 grade (Deputy Manager)": "2026-12-19",
    "Trainee Engineer (Mechanical), E-2": "2026-12-26",
    "Engineer Trainee (Mechanical)": "2026-12-28",
}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def load_style():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as fh:
        html = fh.read()
    match = re.search(r"<style>(.*?)</style>", html, re.S)
    if not match:
        raise SystemExit("could not find the shared style block in index.html")
    return match.group(1)


EXTRA_CSS = """
.wrap{max-width:1180px}
h2{margin:34px 0 14px;font-size:19px;letter-spacing:-.01em}
h2 .kicker{display:block;font-family:'IBM Plex Mono',monospace;font-size:11px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--faint);margin-bottom:6px;font-weight:500}
.lede{max-width:78ch;color:var(--dim);font-size:14.5px;line-height:1.65;margin-bottom:16px}
.lede b{color:var(--text)}
.panel{border:1px solid var(--border);border-radius:14px;background:var(--surface);padding:18px 20px;margin-bottom:18px}
.panel h3{font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--faint);
  font-family:'IBM Plex Mono',monospace;font-weight:500;margin-bottom:14px}
.controls{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end}
.field{display:flex;flex-direction:column;gap:6px}
.field label{font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--dim);font-weight:600}
.field input,.field select{font-family:inherit;font-size:14px;padding:8px 10px;border:1px solid var(--border-strong);
  border-radius:8px;background:var(--surface2);color:var(--text);min-width:150px}
.field input:focus,.field select:focus{outline:2px solid var(--teal-bg);border-color:var(--teal)}
.readout{margin-top:14px;font-size:13.5px;color:var(--dim);border-top:1px dashed var(--border);padding-top:12px}
.readout b{color:var(--text)}
table{width:100%;border-collapse:collapse;font-size:13.5px;background:var(--surface);
  border:1px solid var(--border);border-radius:12px;overflow:hidden}
thead th{text-align:left;font-family:'IBM Plex Mono',monospace;font-size:10.5px;letter-spacing:.1em;
  text-transform:uppercase;color:var(--dim);background:var(--surface2);padding:10px 12px;
  border-bottom:1px solid var(--border-strong);font-weight:600;white-space:nowrap}
tbody td{padding:11px 12px;border-bottom:1px solid var(--border);vertical-align:top;line-height:1.5}
tbody tr:last-child td{border-bottom:none}
tbody tr:hover{background:var(--surface2)}
td.role{font-weight:600}
td.role small{display:block;font-weight:400;color:var(--dim);font-size:12px;margin-top:2px}
td.age{font-family:'IBM Plex Mono',monospace;white-space:nowrap}
.money{font-family:'IBM Plex Mono',monospace;white-space:nowrap}
.when{font-size:12.5px;color:var(--dim)}
.chip{display:inline-block;padding:3px 9px;border-radius:99px;font-size:11.5px;font-weight:600;
  white-space:nowrap;border:1px solid transparent}
.c-open{background:var(--green-bg);color:var(--green);border-color:rgba(26,127,75,.25)}
.c-watch{background:var(--blue-bg);color:var(--blue);border-color:rgba(29,93,140,.22)}
.c-shut{background:var(--red-bg);color:var(--red);border-color:rgba(161,52,52,.22)}
.c-alt{background:var(--plum-bg);color:var(--plum);border-color:rgba(122,59,94,.22)}
.c-exp{background:var(--amber-bg);color:var(--amber);border-color:rgba(160,95,3,.24)}
tr.dimmed td{opacity:.45}
.tl{list-style:none;border-left:2px solid var(--border-strong);margin-left:6px;padding-left:20px}
.tl li{position:relative;padding:0 0 16px 0;font-size:13.5px;line-height:1.6;color:var(--dim)}
.tl li:last-child{padding-bottom:0}
.tl li::before{content:'';position:absolute;left:-26px;top:6px;width:9px;height:9px;border-radius:50%;
  background:var(--surface);border:2px solid var(--teal)}
.tl b{display:block;color:var(--text);font-family:'IBM Plex Mono',monospace;font-size:12px;
  letter-spacing:.06em;text-transform:uppercase;margin-bottom:3px}
.tracks{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;margin-bottom:16px}
.track{border:1px solid var(--border);border-radius:13px;background:var(--surface);padding:16px 18px}
.track .rank{font-family:'IBM Plex Mono',monospace;font-size:10.5px;letter-spacing:.12em;
  text-transform:uppercase;color:var(--faint);display:block;margin-bottom:6px}
.track h4{font-size:15px;margin-bottom:7px;line-height:1.35}
.track p{font-size:13px;line-height:1.62;color:var(--dim)}
.track dl{display:grid;grid-template-columns:auto 1fr;gap:5px 12px;margin-top:11px;
  font-size:12.5px;border-top:1px dashed var(--border);padding-top:11px}
.track dt{color:var(--faint);font-family:'IBM Plex Mono',monospace;font-size:10px;letter-spacing:.05em;
  text-transform:uppercase;padding-top:3px;white-space:nowrap}
.track dd{color:var(--text);margin:0;line-height:1.5}
ol.steps{counter-reset:s;list-style:none;display:grid;gap:12px}
ol.steps li{counter-increment:s;border:1px solid var(--border);border-radius:11px;background:var(--surface);
  padding:14px 16px 14px 52px;position:relative;font-size:13.5px;line-height:1.6;color:var(--dim)}
ol.steps li::before{content:counter(s);position:absolute;left:16px;top:13px;width:22px;height:22px;
  border-radius:6px;background:var(--teal-bg);color:var(--teal);font-family:'IBM Plex Mono',monospace;
  font-size:12px;font-weight:600;display:flex;align-items:center;justify-content:center}
ol.steps b{display:block;color:var(--text);font-size:14px;margin-bottom:3px}
.warn{border-left:3px solid var(--amber);background:var(--amber-bg);border-radius:0 10px 10px 0;
  padding:14px 18px;font-size:13.5px;line-height:1.6;color:var(--text)}
.warn b{display:block;margin-bottom:4px}
.backlink{display:inline-block;margin-top:8px;font-size:13px;color:var(--teal);text-decoration:none;font-weight:600}
.foot{margin-top:36px;padding-top:18px;border-top:1px solid var(--border);font-size:12.5px;
  color:var(--faint);line-height:1.7;max-width:90ch}
.foot a{color:var(--dim)}
@media(max-width:760px){
  .controls{gap:12px}
  .field input,.field select{min-width:120px}
  table{font-size:12.5px}
  thead th,tbody td{padding:8px}
}
"""


def verdict_class(status):
    if status.startswith("Open now"):
        return "c-open"
    if status.startswith("Closed to you"):
        return "c-shut"
    if status.startswith("Alternative"):
        return "c-alt"
    return "c-watch"


def build_html(style):
    rows = []
    for r in ROLES:
        cap = f'{r["max_age"]} years' if r["max_age"] < 90 else "No statutory cap"
        close = CLOSE_BY_ROLE.get(r["role"], "")
        days = ('<span class="chip c-watch js-days" id="days-%s" data-close="%s"></span>' % (slug(r["role"]), close)) if close else ""
        rows.append(
            '<tr data-id="%s" data-close="%s" data-max="%d" data-relax="%s" data-ref="%s" data-exp="%d">'
            '<td class="role">%s<small>%s</small></td>'
            '<td class="age">%s</td>'
            '<td><span class="money">%s</span><br><span class="when">%s</span></td>'
            '<td class="when">%s</td>'
            '<td class="when">%s</td>'
            '<td><span class="chip %s">%s</span> %s <span class="chip c-watch js-verdict" style="display:none"></span></td>'
            "</tr>"
            % (
                slug(r["role"]), close, r["max_age"], r["relax"], r["ref"], r["exp"],
                esc(r["role"]), esc(r["org"]),
                cap,
                esc(r["pay"]), esc(r["monthly"]),
                ("%d year%s" % (r["exp"], "" if r["exp"] == 1 else "s")) if r["exp"] else "None",
                esc(r["window"]),
                verdict_class(r["status"]), esc(r["status"]), days,
            )
        )

    wall = "\n".join(
        '<tr><td class="role">%s</td><td class="age">%s</td><td class="when">%s</td></tr>'
        % (esc(a), esc(b), esc(c)) for a, b, c in AGE_WALL
    )

    pay = "\n".join(
        '<tr><td class="role">%s</td><td class="money">%s</td><td class="money">%s</td><td class="when">%s</td></tr>'
        % (esc(a), esc(b), esc(c), esc(d)) for a, b, c, d in PAY_LADDER
    )

    cal = "\n".join(
        '<li><b>%s</b>%s</li>' % (esc(a), esc(b)) for a, b in CALENDAR
    )

    steps = "\n".join(
        "<li><b>%s</b>%s</li>" % (esc(a), esc(b)) for a, b in ACTIONS
    )

    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mechanical MTech - Rs 1 lakh a month shortlist - Opportunity Tracker</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>__STYLE____EXTRA__</style>
</head>
<body>
<div class="wrap">

<header class="hero">
  <div>
    <h1>Mechanical MTech &rarr; Rs 1 lakh a month</h1>
    <div class="sub">A shortlist built for one profile: 31 years old, MTech in Mechanical Engineering, 1 to 3 years of post-qualification experience, EWS, target about Rs 1 lakh a month on the government or PSU route. Every age limit below is the number the notice itself prints, with the date it reckons age on.</div>
    <div class="meta">Built for: born 2 October 1995 &middot; EWS &middot; MTech Mechanical &middot; 1 to 3 years experience &middot; 13 lanes, 16 age ceilings checked &middot; statuses refreshed <span id="refreshed">6 Dec 2026</span></div>
  </div>
  <div class="statline">
    <div class="stat"><b id="stat-open">1</b><span>Open today</span></div>
    <div class="stat"><b>2</b><span>Civil Services attempts</span></div>
  </div>
</header>

<h2><span class="kicker">The finding</span>The age wall is the whole story</h2>
<p class="lede">The pay target is not the hard part. At 31 with EWS, almost every <b>entry-level</b> engineering job in the central government and the PSUs has already closed on age: engineering services caps at 30, ISRO at 28, BHEL at 27, NTPC at 27, GAIL at 26, NHPC at 30, SSC Junior Engineer at 30. An MTech adds two years to BHEL and nothing anywhere else. What stays open is the set of routes with higher ceilings, and those are the ones worth your next twelve months.</p>

<table>
<thead><tr><th>Route</th><th>Age cap (OC / EWS)</th><th>Where that leaves you at 31</th></tr></thead>
<tbody>
__WALL__
</tbody>
</table>

<h2><span class="kicker">The arithmetic</span>What Rs 1 lakh a month actually means</h2>
<p class="lede">In central government pay the number that matters is the pay level, not the gross someone quotes. At the current dearness-allowance rate a Level 10 post lands just under your target and a Level 11 post clears it. In the PSUs the equivalent is the E-2 and E-3 grades, where the IDA scale plus allowances puts the annual cost-to-company at Rs 14 to 17 lakh. That rules out Level 6 and Level 7 posts such as RRB Junior Engineer as a destination, though they remain a way in.</p>

<table>
<thead><tr><th>Level / grade</th><th>Basic or scale</th><th>Approximate monthly</th><th>Against your target</th></tr></thead>
<tbody>
__PAY__
</tbody>
</table>

<h2><span class="kicker">The shortlist</span>Thirteen lanes, checked against your profile</h2>
<div class="panel">
  <h3>Check the list against your own date of birth</h3>
  <div class="controls">
    <div class="field">
      <label for="dob">Date of birth</label>
      <input type="date" id="dob" value="1995-10-02" min="1980-01-01" max="2008-01-01">
    </div>
    <div class="field">
      <label for="cat">Category</label>
      <select id="cat">
        <option value="OC">OC / general</option>
        <option value="EWS" selected>EWS</option>
        <option value="OBC">OBC (non-creamy layer)</option>
        <option value="SC">SC</option>
        <option value="ST">ST</option>
      </select>
    </div>
    <div class="field">
      <label for="exp">Experience (years)</label>
      <select id="exp">
        <option value="0">Under 1</option>
        <option value="1">1</option>
        <option value="2" selected>2</option>
        <option value="3">3</option>
        <option value="4">4</option>
        <option value="5">5 or more</option>
      </select>
    </div>
  </div>
  <div class="readout" id="readout">Enter your date of birth to see which lanes are actually open to you. Until then the table shows the age limit each notice prints.</div>
</div>

<table id="shortlist">
<thead><tr><th>Role and body</th><th>Age cap</th><th>Pay</th><th>Experience</th><th>Next window</th><th>Verdict</th></tr></thead>
<tbody>
__ROWS__
</tbody>
</table>


<h2><span class="kicker">What to lock in</span>Two prep targets and one fallback</h2>
<p class="lede">You have roughly a year before the next cycle of either real target, and neither of them asks how old you are. That is the point: pick routes where <b>preparation decides the result</b>, and let the ones that closed on age go.</p>

<div class="tracks">
  <div class="track">
    <span class="rank">Primary track</span>
    <h4>APPSC / TGPSC Assistant Executive Engineer</h4>
    <p>The only lane that is both prep-based and pays your target. A written exam on the engineering syllabus you already hold, no GATE score needed, and 503 posts in the 2026 Andhra round alone, including 21 AEE (Mechanical) in Water Resources.</p>
    <dl>
      <dt>Eligible until</dt><dd>49 &mdash; the 44 cap plus 5 years that AP and Telangana give EWS</dd>
      <dt>Next window</dt><dd>2027 cycle, about a year out</dd>
      <dt>Pay</dt><dd>Rs 57,100 - 1,47,760, about Rs 85,000 - 1,00,000 gross</dd>
      <dt>Prep</dt><dd>Engineering subject paper, general studies, one descriptive paper</dd>
    </dl>
  </div>

  <div class="track">
    <span class="rank">Second shot</span>
    <h4>UPSC Civil Services, 2027 and 2028</h4>
    <p>Born 2 October 1995 you sit inside the 32-year ceiling on 1 August 2027 and again on 1 August 2028. Prelims 2027 is on 23 May, five months away and too tight for a first serious attempt; 2028 is the one to aim at, with 2027 as a live rehearsal you get for free.</p>
    <dl>
      <dt>Attempts left</dt><dd>Two, then age-barred from 2029</dd>
      <dt>Your age on 1 Aug 2028</dt><dd>32, against a cap of 32</dd>
      <dt>Pay at entry</dt><dd>Level 10 onwards, about Rs 95,000 - 1,15,000 gross</dd>
      <dt>Prep</dt><dd>About 17 months to Prelims 2028 if you start now</dd>
    </dl>
  </div>

  <div class="track">
    <span class="rank">Fallback</span>
    <h4>RRB Junior Engineer, plus the PSU lateral lane</h4>
    <p>Junior Engineer is a Level 6 post at roughly Rs 55,000 - 65,000, below your target, but it is prep-based and you stay eligible until 33. Running alongside it, every extra year of experience opens more of the E-2 to E-3 lateral lane, which is where the Rs 1.2 to 1.7 lakh posts actually sit.</p>
    <dl>
      <dt>RRB JE cap</dt><dd>33, so two or three more cycles</dd>
      <dt>PSU lateral caps</dt><dd>32 to 36, experience-gated rather than exam-gated</dd>
      <dt>Experience needed</dt><dd>3 to 4 years for E-3</dd>
      <dt>Prep</dt><dd>Diploma-level mechanical plus reasoning and maths</dd>
    </dl>
  </div>
</div>

<div class="warn">
  <b>What is not a track</b>
  Engineering services, ISRO, BHEL, NTPC, NHPC, GAIL and SSC Junior Engineer. EWS buys 10 percent of the vacancies and <b>zero years</b> in central recruitment, so every one of those ceilings stays exactly where it was: 30, 28, 27, 27, 30, 26 and 30. Preparing for them is preparing for a form you cannot submit.
</div>

<h2><span class="kicker">The calendar</span>The next twelve months, in order</h2>
<ul class="tl">
__CAL__
</ul>

<h2><span class="kicker">What to do</span>Five things, starting this month</h2>
<ol class="steps">
__STEPS__
</ol>

<div class="warn">
  <b>Your profile, applied</b>
  Born 2 October 1995, EWS, one to three years of experience, so you are 31 today. Two things follow. First, EWS is a reservation category and not an age relaxation: in central recruitment it adds 10 percent of vacancies and no years, so the engineering services cap stays 30, ISRO 28 and BHEL 27. In Andhra Pradesh and Telangana the state rules do give EWS the same five years as BCs, which lifts the AEE ceiling from 44 to 49. Second, your date of birth puts you inside the Civil Services ceiling for the 2027 and 2028 cycles and outside it from 2029, so you have exactly two attempts and should treat them as two, not as six.
</div>

<div class="foot">
  <p>Sources are the notices themselves: UPSC notification 02/2027 for the Engineering Services Examination 2027 and the UPSC Programme of Examinations 2027; the GATE 2027 information brochure from IIT Madras; the GAIL Executive Trainee notice dated 1 September 2026; the ISRO ICRB advertisement 02(EMC-CEPO)/2026; SSC's Junior Engineer Examination 2026 notice; RRB CEN 04/2026; APPSC notification 27/2026 and TGPSC notifications 01 and 02/G/RB/2026; NLC India Advt 11/2026; NHPC NH/Talent Acquisition/07/2026; BHEL Engineer Trainee 2026; and the 2026 lateral rounds at NTPC, SECI, BEL and BPCL.</p>
  <p>Salary figures marked "approx" are estimates from the basic pay or IDA scale plus prevailing dearness allowance and house-rent allowance, and will differ by city and posting. Vacancy counts, fees and dates change often. Confirm on the official portal linked from each row before you pay a fee or book travel. This is a compilation for one person, not a promise of selection, and not legal or financial advice.</p>
  <a class="backlink" href="../index.html">&larr; Back to Opportunity Tracker</a>
</div>

</div>
<script>
(function () {
  // EWS is a reservation category, not an age relaxation: zero years in
  // central recruitment, but the AP and Telangana state rules give it the
  // same five years as BCs.
  var relaxStd = { OC: 0, EWS: 0, OBC: 3, SC: 5, ST: 5 };
  var relaxAll5 = { OC: 0, EWS: 5, OBC: 5, SC: 5, ST: 5 };

  function ageOn(dob, ref) {
    var a = ref.getUTCFullYear() - dob.getUTCFullYear();
    var m = ref.getUTCMonth() - dob.getUTCMonth();
    if (m < 0 || (m === 0 && ref.getUTCDate() < dob.getUTCDate())) a--;
    return a;
  }

  function run() {
    var dobVal = document.getElementById('dob').value;
    var cat = document.getElementById('cat').value;
    var exp = parseInt(document.getElementById('exp').value, 10);
    var rows = document.querySelectorAll('#shortlist tbody tr');
    var out = document.getElementById('readout');

    if (!dobVal) {
      rows.forEach(function (tr) {
        var v = tr.querySelector('.js-verdict');
        v.style.display = 'none';
        tr.classList.remove('dimmed');
      });
      out.innerHTML = 'Enter your date of birth to see which lanes are actually open to you. Until then the table shows the age limit each notice prints.';
      return;
    }

    var dob = new Date(dobVal + 'T00:00:00Z');
    var open = 0, barred = 0, expShort = 0;

    rows.forEach(function (tr) {
      var max = parseInt(tr.getAttribute('data-max'), 10);
      var ref = new Date(tr.getAttribute('data-ref') + 'T00:00:00Z');
      var need = parseInt(tr.getAttribute('data-exp'), 10);
      var mode = tr.getAttribute('data-relax');
      var table = (mode === 'all5') ? relaxAll5 : relaxStd;
      var bonus = (mode === 'none') ? 0 : table[cat];
      var age = ageOn(dob, ref);
      var v = tr.querySelector('.js-verdict');
      var label, cls;

      if (max >= 90) {
        label = 'No age cap';
        cls = 'c-alt';
      } else if (age > max + bonus) {
        label = 'Age-barred by ' + (age - max - bonus);
        cls = 'c-shut';
      } else if (exp < need) {
        label = 'Needs ' + need + ' yr experience';
        cls = 'c-exp';
      } else {
        label = 'Eligible';
        cls = 'c-open';
      }

      v.textContent = label;
      v.className = 'chip js-verdict ' + cls;
      v.style.display = 'inline-block';
      tr.classList.remove('dimmed');

      if (cls === 'c-shut') barred++;
      else if (cls === 'c-exp') expShort++;
      else open++;
    });

    out.innerHTML = 'At <b>' + ageOn(dob, new Date()) + ' years</b> today: <b>' + open +
      ' of ' + rows.length + '</b> lanes are open on age and experience, <b>' + expShort +
      '</b> need more experience, and <b>' + barred + '</b> are closed on age. Age is checked on each notice own cut-off date, not today.';
  }

  ['dob', 'cat', 'exp'].forEach(function (id) {
    document.getElementById(id).addEventListener('input', run);
    document.getElementById(id).addEventListener('change', run);
  });
  run();
})();
</script>
</body>
</html>
""" .replace("__STYLE__", style).replace("__EXTRA__", EXTRA_CSS) \
    .replace("__WALL__", wall).replace("__PAY__", pay) \
    .replace("__ROWS__", "\n".join(rows)).replace("__CAL__", cal).replace("__STEPS__", steps)


def write_csv():
    path = os.path.join(OUT_DIR, "career-shortlist.csv")
    cols = ["lane", "role", "organisation", "route", "age_limit_open_category",
            "age_relaxation", "age_reference_date", "pay_scale", "approx_monthly",
            "experience_years", "next_window", "close_date", "status", "source"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in ROLES:
            w.writerow([
                r["lane"], r["role"], r["org"], r["route"],
                "No cap" if r["max_age"] >= 90 else r["max_age"],
                "OBC +3, SC/ST +5" if r["relax"] == "std" else
                ("every reserved category +5" if r["relax"] == "all5" else "none"),
                r["ref"], r["pay"], r["monthly"], r["exp"], r["window"],
                CLOSE_BY_ROLE.get(r["role"], ""), r["status"], r["source"],
            ])
    return path


def patch_index():
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    if "personal-roadmap/" in html:
        return False

    card = """  <a class="card" href="personal-roadmap/Mechanical_Career_Roadmap.html">
    <span class="tag t-study">Personal shortlist</span>
    <h3>Mechanical MTech &rarr; Rs 1 lakh a month</h3>
    <p>A shortlist built for one profile &mdash; 31, MTech Mechanical, 1 to 3 years experience, open category &mdash; with the age limit each notice prints, the pay level behind each number, and the twelve-month calendar that follows.</p>
    <div class="nums">13 lanes &middot; 16 age ceilings checked &middot; 2 open today &middot; 7 in the next twelve months</div>
    <span class="go">Open the career roadmap &rarr;</span>
  </a>

</div>"""
    html = html.replace("\n</div>\n\n<h2>What changed in this update</h2>", "\n" + card + "\n\n<h2>What changed in this update</h2>", 1)

    html = html.replace("<b>7</b><span>Datasets</span>", "<b>8</b><span>Datasets</span>", 1)

    change = """<div class="chg">
  <div class="date">6 December 2026</div>
  <ul>
    <li><b>A personal shortlist page added</b> &mdash; <a href="personal-roadmap/Mechanical_Career_Roadmap.html">Mechanical MTech to Rs 1 lakh a month</a>, built for one profile: 31 years old, MTech Mechanical, 1 to 3 years of experience, open category. Thirteen lanes, each carrying the age limit the notice itself prints and the date it reckons age on, plus the pay level behind each figure and the next expected window.</li>
    <li><b>The finding worth acting on</b> &mdash; at 31 in the open category the entry-level central pipeline has already closed on age: ESE 30, ISRO 28, BHEL 27 (29 with a two-year PG), NTPC 27, GAIL 26, NHPC 30, SSC JE 30. What remains is state PSC engineering posts at 44, Civil Services at 32 for one cycle, RRB JE at 33, and the PSU experienced and lateral grades at 32 to 36.</li>
    <li><b>One window open today</b> &mdash; NLC India Advt 11/2026, 145 executive posts from E2 to E7, with the E-3 grade open to age 32 and a CTC of about Rs 17.4 lakh a year. Registration closes 19 December 2026.</li>
    <li><b>The page checks your own date of birth</b> &mdash; enter a date of birth and a category and every row is re-tested on that notice own cut-off date, so an extended deadline or a different crucial date does not silently change the answer.</li>
  </ul>
</div>

"""
    html = html.replace('<div class="chg">\n  <div class="date">3 December 2026</div>', change + '<div class="chg">\n  <div class="date">3 December 2026</div>', 1)

    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    return True


def patch_readme():
    path = os.path.join(ROOT, "README.md")
    with open(path, encoding="utf-8") as fh:
        md = fh.read()
    if "personal-roadmap/" in md:
        return False

    md = md.replace("organised into seven datasets", "organised into eight datasets", 1)
    md = md.replace("Last updated: **3 December 2026**.", "Last updated: **6 December 2026**.", 1)

    md = md.replace(
        "| Study pathways by level | [/study-pathways/Study_Pathways_Finder.html](https://arjuntheunique.github.io/opportunity-tracker/study-pathways/Study_Pathways_Finder.html) |",
        "| Study pathways by level | [/study-pathways/Study_Pathways_Finder.html](https://arjuntheunique.github.io/opportunity-tracker/study-pathways/Study_Pathways_Finder.html) |\n"
        "| Personal shortlist — Mechanical MTech, Rs 1 lakh a month | [/personal-roadmap/Mechanical_Career_Roadmap.html](https://arjuntheunique.github.io/opportunity-tracker/personal-roadmap/Mechanical_Career_Roadmap.html) |",
        1,
    )

    section = """### 8. `personal-roadmap/` — one profile, worked through

A shortlist built for a single profile: 31 years old, MTech in Mechanical Engineering, 1 to 3 years of post-qualification experience, open category, target about Rs 1 lakh a month on the government or PSU route.

- **`Mechanical_Career_Roadmap.html`** — 13 lanes, each carrying the age limit the notice itself prints and the date it reckons age on, the pay level behind each figure, the experience each post asks for and the next expected window. Enter your date of birth, category and experience and every row is re-tested on that notice's own cut-off date.
- **`career-shortlist.csv`** — the same 13 lanes as data, with the official portal for each.
- **The finding** — at 31 in the open category the entry-level central pipeline has closed on age (ESE 30, ISRO 28, BHEL 27 or 29, NTPC 27, GAIL 26, NHPC 30, SSC JE 30). What remains open is state PSC engineering posts (44), Civil Services (32, one cycle), RRB JE (33) and the PSU experienced and lateral grades (32 to 36).
- Built by `scripts/build_roadmap.py`.

"""
    md = md.replace("## Automatic refresh", section + "## Automatic refresh", 1)

    with open(path, "w", encoding="utf-8") as fh:
        fh.write(md)
    return True


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    style = load_style()
    page = build_html(style)
    with open(os.path.join(OUT_DIR, "Mechanical_Career_Roadmap.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    csv_path = write_csv()
    print("wrote", os.path.join(OUT_DIR, "Mechanical_Career_Roadmap.html"), len(page), "bytes")
    print("wrote", csv_path, len(ROLES), "rows")
    print("index patched:", patch_index())
    print("readme patched:", patch_readme())


if __name__ == "__main__":
    main()
