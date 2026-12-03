# Changes ready to publish — 3 December 2026

Every file here is already committed locally on top of `main` (`10031d7`).
The push was refused: the GitHub connection for this repo is **read-only**
(`Resource not accessible by integration`, HTTP 403), so these files need to
be uploaded by hand, or write access granted and the push re-run.

## What changed

**New folder `contract-work/`**
- `contract-work.csv` — 15 contract/temporary/outsourced posts open on 3 Dec 2026
- `contract-work-sources.csv` — 35 source portals, each opened and recorded
  (5 carry contract posts today, 8 did not load)
- `Contract_Work.xlsx` — Overview, Open contract posts, Sources checked
- `Contract_Work_Finder.html` — posts + the verified source table

**New folder `exam-cycles/`**
- `exam-cycles.csv` — 228 cycle records across 76 exams (2024-25 to 2026-27)
- `Exam_Cycles.xlsx` — Overview, Predictions, Cycle history sheets
- `Exam_Cycles_Predictions.html` — next expected window per exam, with confidence

**New folder `fellowships/`**
- `fellowships.csv` — 47 fellowships: 21 government, 9 NGO/trust, 17 multinational
- `Fellowships.xlsx` — Overview sheet + filterable Fellowships sheet
- `Fellowships_Finder.html` — filter by funder type, status, level and free text

**Edited**
- `newspapers/scholarships.csv` — 50 → 47 rows (the two fellowship rows moved
  out; the National Renewable Energy Fellowship is now covered in the
  fellowships file under its fuller entry)
- `newspapers/Opportunity_Finder.html` — 126 → 123 entries, counters corrected
- `index.html` — fellowships card added, stats 583 → 627 entries / 4 → 5 datasets
- `README.md` — new dataset section, live links, counts, update-log entry, and an
  honest description of the scheduled job that replaces the old claim

**New automation**
- `.github/workflows/refresh-status.yml` — deadline sweep, Mondays and Thursdays
  09:00 IST, plus a manual **Run workflow** button
- `scripts/refresh_status.py` — the sweep itself
- `scripts/build_fellowships.py` — rebuilds the fellowships CSV, workbook and page
- `scripts/build_exam_cycles.py` — rebuilds the exam-cycle CSV, workbook and prediction page
- `scripts/build_contract_work.py` — rebuilds the contract-work CSV, workbook and page

## How to upload

Drag-and-drop, keeping the folder structure:

1. `fellowships/`, `exam-cycles/` and `contract-work/` → repository root (creates the folders)
2. `.github/` and `scripts/` → repository root
3. Overwrite `README.md`, `index.html`,
   `newspapers/scholarships.csv`, `newspapers/Opportunity_Finder.html`

Or with git, from a clone:

```
cp -r fellowships .github scripts /path/to/opportunity-tracker/
cp README.md index.html /path/to/opportunity-tracker/
cp newspapers/scholarships.csv newspapers/Opportunity_Finder.html /path/to/opportunity-tracker/newspapers/
cd /path/to/opportunity-tracker && git add -A && git commit -m "Split fellowships; add scheduled refresh job" && git push
```

## After the push

The push itself fixes the site: Pages last built from the 5 November commit
because the deployment for `10031d7` failed with `startup_failure`. A new commit
triggers a fresh build.

Then test the job once: **Actions → Refresh deadlines and statuses → Run workflow**.
If the commit step fails on permissions, set
**Settings → Actions → General → Workflow permissions → Read and write**.
