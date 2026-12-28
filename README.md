# SQL & Python Data Quality Automation — Healthcare Claims

An end-to-end data-quality pipeline that validates healthcare claims data
before it reaches reporting. Built with **SQL** and **Python (Pandas)** to
mirror real payer-side validation work: automated checks, quarantine of bad
records with reasons, a quality scorecard, and a pass/fail quality gate.

> All data is synthetic — no real PHI. Defects (duplicates, null keys,
> orphan references, invalid amounts/dates/codes) are injected deliberately
> and reproducibly so every check can be verified.

## What it does

1. **Generates** 25,250 synthetic claims + 3,000 members + 400 providers (`src/generate_data.py`)
2. **Loads** data into SQLite and runs **6 SQL quality checks** (`sql/quality_checks.sql`):
   duplicate claim IDs, null critical fields, orphan member/provider keys,
   invalid amounts (negative paid, allowed > billed, paid > allowed),
   invalid dates (paid before service, future service), invalid ICD-10 codes
3. **Quarantines** every failing record with the exact checks it failed (`reports/quarantine.csv`)
4. **Publishes** only validated records (`data/claims_clean.csv`) for downstream reporting
5. **Scores** data quality and applies a **95% quality gate** (`reports/summary.json`)
6. **Reports** results as an HTML dashboard + charts (`reports/data_quality_report.html`)

## Results (latest run)

| Metric | Value |
|---|---|
| Total records | 25,250 |
| Clean records | 23,974 |
| Quarantined | 1,276 |
| Quality score | 94.95% |
| Quality gate (95%) | FAIL — correctly blocked |

Top defects: duplicates (250), null critical fields (230),
orphan keys (209), invalid amounts (180), invalid dates (120),
invalid diagnosis codes (60).

## How to run

```bash
pip install -r requirements.txt
python src/generate_data.py
python src/pipeline.py
# open reports/data_quality_report.html
```

## Skills demonstrated

Advanced SQL (CTEs, window functions, anti-joins, reconciliation),
Python/Pandas ETL, data validation & quarantine design, healthcare claims
domain (billed/allowed/paid, ICD-10, procedure codes, HIPAA-safe synthetic
data), automated quality gates, reporting/visualization, schedulable design
(cron / Airflow / Azure Data Factory ready).

## Project structure

```
src/generate_data.py    synthetic data + defect injection
src/pipeline.py         SQL checks, quarantine, scorecard, HTML report
sql/quality_checks.sql  standalone SQL checks + monthly reconciliation
data/                   raw + clean datasets
reports/                scorecard, quarantine, summary, charts, HTML report
tests/test_pipeline.py  validation tests
```
