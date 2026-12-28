# Resume bullets — copy/paste ready

## Project title line
**Healthcare Claims Data Quality Automation** | SQL, Python (Pandas), SQLite, ETL

## Bullets (pick 3–4)
- Built an end-to-end SQL + Python data-quality automation pipeline validating 25,000+ healthcare claims records across 6 automated checks (duplicates, null keys, orphan member/provider references, invalid billed/allowed/paid amounts, invalid service/paid dates, invalid ICD-10 codes).
- Designed a quarantine workflow that isolates failing records with exact failure reasons, publishing only validated data for downstream reporting and preventing bad data from reaching dashboards.
- Implemented a data-quality scorecard and 95% quality gate with an HTML report and charts, giving stakeholders a clear pass/fail signal before data release.
- Wrote advanced SQL (CTEs, window functions, anti-joins) for referential-integrity checks and monthly billed vs. allowed vs. paid reconciliation.
- Generated HIPAA-safe synthetic claims, member, and provider datasets with reproducible defect injection to test validation logic without real PHI.

## One-line version (if space is tight)
- Automated healthcare claims data-quality validation (SQL + Python) over 25K+ records with quarantine, scorecard, and quality-gate reporting.

## Interview talking points
- Why quarantine instead of dropping: auditability — every rejected record keeps its failure reasons.
- Why a quality gate: reporting should fail loudly, not silently publish wrong numbers.
- How it scales: same checks port to SQL Server/Snowflake; pipeline is schedulable via cron/Airflow/ADF.
