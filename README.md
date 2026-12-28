# Healthcare Claims Data Quality Automation

I built this project to practice the kind of data validation work I do as a
data analyst — checking claims data before it goes into reports, instead of
finding errors after a dashboard is already wrong.

The pipeline takes healthcare claims data, runs a set of quality checks in
SQL, moves the bad records into a quarantine file with the reason they failed,
and only lets clean records through for reporting.

All the data here is synthetic (I generated it myself), so there's no real
patient information. I deliberately added errors — duplicates, missing IDs,
wrong amounts, bad dates — so I could test whether the checks actually catch
them.

## Checks included

- Duplicate claim IDs
- Missing member / provider / procedure values
- Claims pointing to members or providers that don't exist
- Negative paid amounts, allowed amount higher than billed, paid higher than allowed
- Paid date before service date, future service dates
- Invalid diagnosis (ICD-10) codes

## Results from my run

- 25,250 claims checked
- 23,974 clean records
- 1,276 records quarantined
- Data quality score: 94.95%
- My quality gate is 95%, so this batch would be blocked from reporting
  until the source issues are fixed — which is the point of the gate.

## How to run

```bash
pip install -r requirements.txt
python src/generate_data.py
python src/pipeline.py
```

Then open `reports/data_quality_report.html` to see the summary.

## What I used

SQL, Python, Pandas, SQLite, Matplotlib, Power BI

## Folder structure

- `src/generate_data.py` — creates the synthetic members, providers and claims data
- `src/pipeline.py` — runs the checks, quarantine, scorecard and report
- `sql/quality_checks.sql` — the SQL checks written out separately
- `data/` — raw and cleaned datasets
- `reports/` — scorecard, quarantine file and HTML report
- `tests/` — a quick test to make sure clean + quarantined records reconcile
- `powerbi/` — Power BI-ready datasets, DAX measures and dashboard build guide

## What I learned / next steps

- Quarantining bad records with reasons is much more useful than just deleting
  them, because the source team can actually fix the root cause.
- Next I want to schedule this to run daily and add an email alert when the
  quality score drops below the gate.
