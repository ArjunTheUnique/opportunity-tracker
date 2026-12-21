# Opportunity Tracker

Scholarships, fellowships, internships, government notifications, live exam notifications, career-magazine coverage and study pathways for students and job-seekers in India, with a strong **Andhra Pradesh** focus.

Everything here is compiled from official portals and published coverage, then organised into eight datasets. Each dataset comes as an **Excel workbook** (filterable), a **CSV** (reusable anywhere) and an **interactive HTML page** — and every HTML page now includes a **personal eligibility check**.

Last updated: **21 December 2026**.

---

## Check it live

Everything here is published as a browsable site — no download needed:

**[arjuntheunique.github.io/opportunity-tracker](https://arjuntheunique.github.io/opportunity-tracker/)**

| What | Live link |
|---|---|
| Landing page — everything in one place | [/](https://arjuntheunique.github.io/opportunity-tracker/) |
| Scholarships, internships & govt notifications | [/newspapers/Opportunity_Finder.html](https://arjuntheunique.github.io/opportunity-tracker/newspapers/Opportunity_Finder.html) |
| Fellowships — government, NGO, multinational | [/fellowships/Fellowships_Finder.html](https://arjuntheunique.github.io/opportunity-tracker/fellowships/Fellowships_Finder.html) |
| Exam cycles & next expected openings | [/exam-cycles/Exam_Cycles_Predictions.html](https://arjuntheunique.github.io/opportunity-tracker/exam-cycles/Exam_Cycles_Predictions.html) |
| Contract, temporary & outsourced posts | [/contract-work/Contract_Work_Finder.html](https://arjuntheunique.github.io/opportunity-tracker/contract-work/Contract_Work_Finder.html) |
| Career magazine content extraction | [/career-magazines/Career_Magazine_Finder.html](https://arjuntheunique.github.io/opportunity-tracker/career-magazines/Career_Magazine_Finder.html) |
| Live AP state & central exam notifications | [/live-exam-notifications/Live_Exam_Notifications.html](https://arjuntheunique.github.io/opportunity-tracker/live-exam-notifications/Live_Exam_Notifications.html) |
| Study pathways by level | [/study-pathways/Study_Pathways_Finder.html](https://arjuntheunique.github.io/opportunity-tracker/study-pathways/Study_Pathways_Finder.html) |
| Personal shortlist — Mechanical MTech, Rs 1 lakh a month | [/personal-roadmap/Mechanical_Career_Roadmap.html](https://arjuntheunique.github.io/opportunity-tracker/personal-roadmap/Mechanical_Career_Roadmap.html) |

---

## Check your own eligibility

The three opportunity tools have a **"Filters & my profile"** panel at the top. Enter your **age** and tick your **community/caste** and **education** (and optionally gender), and every card immediately shows one of:

- **Eligible** — you pass every check the data can make
- **Not eligible** — with the reason, e.g. *"Age: this needs 18 to 25 years; you entered 31"*
- **Check details** — nothing disqualifies you, but the notice doesn't state an age limit (or gives a birth-date window), so you must confirm it yourself

There's a **"Hide items I am not eligible for"** toggle, and the results bar counts how many items match your profile. Age limits are read from what each notice actually states — the tool never guesses a number. **Brahmin is treated as OC** (as in Andhra Pradesh's reservation categories), and items marked *open to all* count as eligible for every community.

---

## Repository structure

```
opportunity-tracker/
├── newspapers/               Press notifications log (Apr-Oct 2026)
├── fellowships/              Government, NGO and multinational fellowships
├── exam-cycles/              Cycle history and next expected opening per exam
├── contract-work/            Contract, temporary and outsourced government posts
├── career-magazines/         8 career / exam magazines (Apr 2025 - Nov 2026)
├── live-exam-notifications/  Live AP state + central exam notifications (refreshed twice weekly)
└── study-pathways/           "What to study next" after each education level
```

### 1. `newspapers/` — press notifications log

Coverage: **April 2026 – December 2026** (rolling), compiled from Eenadu (Pratibha), Sakshi (Education), Andhrajyothy, The Hindu and Times of India coverage, cross-checked against official portals.

`Notifications_Log_Apr-Sep_2026.xlsx` · `scholarships.csv` (47) · `internships.csv` (36) · `govt-jobs-exams.csv` (40) · `Opportunity_Finder.html` (123 entries, with eligibility check)

### 2. `fellowships/` — government, NGO and multinational fellowships

**47 fellowships**, split out of the scholarships list so they can be read on their own: 21 government (CSIR/UGC/DBT/ICMR/ICAR JRF, PMRF, INSPIRE, ANRF Ramanujan and N-PDF, AICTE ADF, National Renewable Energy Fellowship), 9 NGO / foundation / trust (Inlaks, Aga Khan, J N Tata, Narotam Sekhsaria, Lady Meherbai D Tata, K C Mahindra, Rotary Peace, Homi Bhabha, DBT-Wellcome), and 17 multinational or foreign-government (Gates Cambridge, Rhodes, Chevening, Commonwealth, Fulbright-Nehru, Erasmus Mundus, DAAD EPOS, Knight-Hennessy, Google and Microsoft Research, QECS, Eiffel).

A row qualifies as a fellowship when it is a stipend-bearing research or training programme, or a named fellowship that funds study or research. Plain fee-waiver and means-based scholarships stay in `newspapers/scholarships.csv`. Loan scholarships are repayable and are marked as such in the Award column.

`Fellowships.xlsx` (Overview + Fellowships sheet, filterable) · `fellowships.csv` (47) · `Fellowships_Finder.html` (47 entries, filter by funder type, level, status and free text)

### 3. `exam-cycles/` — cycle history and predictions

**76 recurring exams and scholarship cycles, 228 cycle records** covering 2024-25 to 2026-27. For each exam the page shows the notification date, application window and exam date of the last three cycles, then the window it is expected to open next with a confidence level.

Groups: UPSC (11), SSC (7), RRB/Railways (6), banking — IBPS/SBI/RBI/NABARD (10), APPSC (10), AP police and recruitment (3), AP entrance tests (9), national entrance tests (15), scholarship cycles (5).

Confidence is earned, not assumed: **high** (25) where the exam opened in the same fortnight for two or more cycles or the body published an annual calendar, **medium** (22) where the cycle drifted by weeks, **low** (29) where it is irregular — APPSC Group-I, NABARD Grade A, SBI Junior Associate. A date the source did not publish reads "not stated" rather than being guessed.

`Exam_Cycles.xlsx` (Overview, Predictions, Cycle history) · `exam-cycles.csv` (228) · `Exam_Cycles_Predictions.html` (76 exams, filter by group, confidence and free text)

### 4. `contract-work/` — contract, temporary and outsourced posts

Government work that is **not** regular commission recruitment: contract, temporary, outsourced and tenure posts hired by a society, district unit, municipal body, PSU or outsourced arrangement. AP focus, plus central bodies that hire in Andhra Pradesh.

**15 posts were open for applications on 3 December 2026**, with pay, age limit and eligibility read from the notification PDFs: APCRDA (3 notifications, 13 posts across sustainability, strategy and fund mobilisation), APMDC Chief Financial Officer (₹3.5 lakh/month, 3-year contract), APGENCO Director (Coal & Logistics) on tenure, and HBCH&RC Visakhapatnam (Tata Memorial Centre) outsourced technician, project technical support and senior resident posts.

**35 sources were opened and checked**, recorded with what each publishes and whether it loaded: 5 currently carry contract posts, 8 refused to load from the checking environment (NHM AP, APVVP, APMSIDC, AP Endowments, APREIS, APSWREIS, DRDO, APSSDC) — marked as unreachable, not as empty, because that is the biggest gap in the AP picture and those need re-checking from an Indian connection.

`Contract_Work.xlsx` (Overview, Open contract posts, Sources checked) · `contract-work.csv` (15) · `contract-work-sources.csv` (35) · `Contract_Work_Finder.html`

### 5. `career-magazines/` — 8 career & exam magazines

Coverage: **April 2025 – November 2026** — more than 18 months, and rolling forward. One Excel workbook per magazine, each with its own Overview and Log sheet. Sections: **scholarships & fellowships, internships, admissions / entrance exams** (government job recruitment deliberately excluded).

Magazines: Employment News · Pratiyogita Darpan · Competition Success Review · Civil Services Chronicle · Banking Services Chronicle · Samanya Gyan Darpan · Success Mirror · Udyoga Sopanam

`<Magazine>_Log_Apr2025-Sep2026.xlsx` (8 files) · `career-magazines-log.csv` (247 entries) · `Career_Magazine_Finder.html` (247 entries, with eligibility check)

### 3. `live-exam-notifications/` — live AP state + central exams

Currently open and recently closed recruitment and entrance-exam notifications, verified against official portals: APPSC, AP SLPRB, AP CET portals (EAPCET, ECET, ICET, PGECET, EdCET, LAWCET, POLYCET, PGCET, DEECET), AP High Court, Dr NTR UHS, UPSC, SSC, RRB, IBPS, SBI, RBI, NTA and defence bodies.

`live-exam-notifications.csv` · `Live_Exam_Notifications.xlsx` · `Live_Exam_Notifications.html` (96 notifications, with eligibility check)

Age limits here are taken **directly from each notification**, so the eligibility verdict is reliable. Where a notice gives only a birth-date window (or the age clause is in a detailed notice not yet published), the range is left blank rather than guessed.

### 7. `study-pathways/` — what to study next

For each level completed — Class 10, Intermediate, ITI, Diploma, any Degree, B.Tech, Law, Medicine, PG — the courses you can pursue next, with entrance exams, eligibility, AP routes and career outcomes.

`Study_Pathways_By_Level.xlsx` · `study-pathways.csv` · `Study_Pathways_Finder.html` (114 pathways)

---

### 8. `personal-roadmap/` — one profile, worked through

A shortlist built for a single profile: born 2 October 1995 (31 today), EWS, MTech in Mechanical Engineering, 1 to 3 years of post-qualification experience, target about Rs 1 lakh a month on the government or PSU route.

- **`Mechanical_Career_Roadmap.html`** — 13 lanes, each carrying the age limit the notice itself prints and the date it reckons age on, the pay level behind each figure, the experience each post asks for and the next expected window. Enter your date of birth, category and experience and every row is re-tested on that notice's own cut-off date.
- **`career-shortlist.csv`** — the same 13 lanes as data, with the official portal for each.
- **The finding** — EWS is a reservation category, not an age relaxation: it adds 10 percent of vacancies and no years in central recruitment, so the entry-level pipeline stays shut (ESE 30, ISRO 28, BHEL 27 or 29, NTPC 27, GAIL 26, NHPC 30, SSC JE 30). What stays open is state PSC engineering posts at 44, which becomes 49 with the five years AP and Telangana give EWS; Civil Services at 32 for the 2027 and 2028 cycles only; RRB JE at 33; and the PSU experienced and lateral grades at 32 to 36.
- **Two prep targets** — APPSC / TGPSC Assistant Executive Engineer (prep-based, eligible until 49, about a year to the next cycle) and Civil Services 2028 (the second and last attempt the date of birth allows). RRB JE is the fallback.
- Built by `scripts/build_roadmap.py`; kept current by `scripts/sync_roadmap.py`, which runs in the twice-weekly sweep, recomputes every days-left badge, flips a lane to Closed once its date passes, and recounts the open-window counter.

## Automatic refresh

A scheduled job, `.github/workflows/refresh-status.yml`, runs **twice a week (Mondays and Thursdays, 09:00 IST)** and can also be started by hand from **Actions → Refresh deadlines and statuses → Run workflow**. Each run:

1. Reads every dataset CSV and finds the closing date already recorded in each row
2. Rewrites that row's `Status` with an exact "N days left", so nothing shows as open after its last date
3. Pushes those statuses into the HTML pages — each page carries its own copy of the data, so without this step the CSVs and the pages drift apart — and updates the page counters and "status refreshed" date
4. Updates the "Last updated" date above
5. Commits and pushes only if something changed — the push then rebuilds the site

That job keeps dates and statuses honest. **Adding new listings is still a research pass**: entries are compiled from official portals and magazine coverage, checked by hand, and then rebuilt into the CSV, workbook and page together. Previously this README described a scheduled job that did not exist in the repository; the workflow above is the real one.

### Update log

- **3 December 2026 (contract work, exam cycles, fellowships split, scheduled job added)** — New `contract-work/` dataset: 15 contract/temporary/outsourced government posts open today, plus 35 source portals opened and checked (5 carrying contract posts, 8 unreachable from the checking environment). Also: new `exam-cycles/` dataset: 76 recurring exams and scholarship cycles with 228 cycle records (2024-25 to 2026-27) and the window each is expected to open next, with a confidence level. It exists so a closed exam still tells you when to look again. Also: Fellowships are now their own dataset: `fellowships/` with 47 entries (21 government, 9 NGO/trust, 17 multinational/foreign), a workbook and a filterable finder page. Three rows left `scholarships.csv` (50 → 47) — ICAR JRF/SRF and the National Fellowship for ST students moved across, and the National Renewable Energy Fellowship is covered in the new file under its fuller entry. The Opportunity Finder and this README were updated to match (126 → 123 entries). A real scheduled job was added (`.github/workflows/refresh-status.yml`): the repository previously had none, so the twice-weekly claim in this file was not true. Its first test run found 99 stale statuses, 61 of them items still shown as open whose last date had already passed.

- **12 November 2026 (status and accuracy refresh)** — Deadline sweep across all five lists. 37 entries whose stated last date had passed since the 5 November pass now show as closed: 12 government notifications (eight APPSC notifications extended to 9 November, RRB NTPC Graduate CEN 06/2026 and SSC NTPC Graduate CEN 06/2026 on 6 November, and two batches that closed on 5 November), 20 live exam notifications, 4 career-magazine entries and 1 internship. **APPSC Group-II Services (37/2026, 686 posts) now reads as open** — applications began on 10 November and close on 30 November 2026. Every open item's countdown was recalculated (the 19 National Scholarship Portal schemes on the extended 30 November deadline now show 18 days left, NMMS 3 days). Still open and closing within ten days: TES-57 (12 November), RRB NTPC Under-Graduate CEN 07/2026 (13 November), NMMS (15 November), NIFTEE 2027 (16 November), JEE Main 2027 Session 1 and APPSC Assistant Executive Engineer (22 November). The page counters on the Opportunity Finder (102 → 126), the magazine page (232 → 247) and the live exam page (88 → 96) were stale and now match their data, and the live page's "open now" figure was corrected to the 5 notifications taking applications today. **No new listings were added in this pass** — web verification was off for this run, so it is a status and accuracy refresh built strictly on dates already recorded and sourced in each row.

- **5 November 2026 (verified pass, web search on)** — 20 scholarship rows corrected against the National Scholarship Portal itself: most NSP schemes were extended from 31 October to **30 November 2026** — PM-USP CSSS (renewal), PM YASASVI Top Class Education in College, AICTE Pragati, Saksham and Swanath, ICAR NTS-UG, PGS, NTS-PG and JRF/SRF, National Scholarship for PG Studies, PMSS for CAPF/Assam Rifles and for wards of police personnel martyred in terror or Naxal attacks, PM USP J&K/Ladakh, Post-Matric and Top Class Education for students with disabilities, National Renewable Energy Fellowship and Ishan Uday NER — and **NMMS to 15 November 2026**. Two schemes did close on 31 October and stay closed: Beedi/Cine/IOMC/LSDM pre- and post-matric, and Free Coaching for SCs, OBCs and PM CARES children. Four UPSC 2027 notifications added to the live exam list from the Commission's Programme of Examinations 2027: CISF AC(EXE) LDCE (notification 25 November 2026, apply to 15 December), NDA & NA (I) and CDS (I) 2027 (notification 2 December, apply to 22 December), CBI (DSP) LDCE (notification 16 December, apply to 5 January 2027) and Civil Services (Preliminary) 2027 (notification 13 January 2027, apply to 2 February 2027; prelims 23 May 2027). In the magazine log a SNAP 2025 row was closed and SNAP 2026 registration pinned to 25 November 2026.

- **5 November 2026** — Full deadline sweep across all five lists. 95 entries whose stated last date had passed were moved to closed: 34 scholarships (mostly the National Scholarship Portal cycle that ended 31 October), 5 internships, 8 government job/exam notifications, 34 career-magazine entries and 14 live exam notifications. Every entry still open now carries its exact closing date, and anything closing within ten days shows the days remaining. Three APPSC notifications close today at 11:59 PM (Forest Range Officers 16/2026, Executive Officer Grade-III 23/2026, Supervisor Grade-I 13/2026), the five notifications extended to 9 November have four days left, and APPSC Group-II (37/2026, 686 posts) opens on 10 November. No new listings were added in this pass — it is a status and accuracy refresh only.

- **29 October 2026** — APPSC extended the last date for five notifications (Group-I 07/2026, Assistant Environmental Engineer 08/2026, Horticulture Officer 19/2026, Hostel Welfare Officer Grade-II 25/2026, and Assistant Social Welfare / Tribal Welfare Officer 26/2026) to **9 November 2026**, with no further extension; all five rows updated. APPSC **Group-II (37/2026, 686 posts)** added with applications opening 10 November. Sixteen NSP scholarship schemes that were live on the portal but missing from the log were added (PM USP J&K/Ladakh, National Scholarship for PG Studies, PMSS for CAPF/Assam Rifles/Railways/police-martyrs' wards, ICAR PGS/NTS-PG/JRF-SRF, and the disability, ST and SC top-class schemes); **PM YASASVI Top Class Education in Schools** reopened to 30 November. The magazine log gained the November 2026 admissions/entrance entries (CLAT 2027, UGC NET and CSIR-UGC NET December 2026, NIFTEE 2027, NMAT 2026-27).

## Method and caveats

- Print/scanned archives of these publications are not publicly accessible in bulk, so entries come from each publication's own website or web edition where available, plus official notification portals elsewhere.
- Each row's **Source(s)** column links where the facts were verified; the **Notes** column says whether appearance in a specific magazine issue was directly verified or inferred from that magazine's normal coverage.
- **Deadlines, fees and vacancy counts change.** Always verify on the official link in each row before relying on any date.
- This is an information compilation, not an endorsement, and not personal career or financial advice. Never apply through third-party paid agents — apply only on the official portals.

## Using the tools and CSVs

Open any `.html` file in a browser (desktop or mobile) — everything runs locally, nothing is sent anywhere. The filter panel is collapsible and starts collapsed on small screens. The CSVs load straight into Excel, Google Sheets, `pandas.read_csv` or any database.
