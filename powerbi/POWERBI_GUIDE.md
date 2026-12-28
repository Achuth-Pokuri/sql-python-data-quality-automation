# Power BI Dashboard — Build Guide

I added a Power BI layer on top of the SQL + Python pipeline so the quality
results are easy to explore visually.

## 1. Load the data
In Power BI Desktop: Get Data > Text/CSV, load these files from this folder:
- fact_claims_clean.csv (23,974 validated claims)
- dim_member.csv, dim_provider.csv
- quality_scorecard.csv, quarantine_summary.csv, monthly_summary.csv

## 2. Relationships (Model view)
- fact_claims_clean[member_id]   -> dim_member[member_id]
- fact_claims_clean[provider_id] -> dim_provider[provider_id]

## 3. Measures
Open measures.dax in this folder and add each measure
(Modeling > New measure): Total Claims, Total Billed/Allowed/Paid,
Paid to Billed %, Avg Paid per Claim, Denial Rate %, Failed Records.

## 4. Dashboard page 1 — Data Quality
- KPI cards: quality score 94.95%, clean records 23,974, quarantined 1,276, gate 95%
- Bar chart: quality_scorecard[check] vs failed_records
- Table: quarantine_summary (claim, member, provider, failed_checks)
- Slicer: failed_checks

## 5. Dashboard page 2 — Claims Overview
- KPI cards: Total Claims, Total Paid, Paid to Billed %, Denial Rate %
- Line chart: monthly_summary[service_month] vs paid
- Bar chart: dim_provider[specialty] vs Total Paid
- Map/bar: dim_member[state] vs Total Claims
- Slicers: claim_status, plan_type, service_month

## 6. Publish
Save as claims-data-quality.pbix, then Publish to Power BI Service
and add the report link/screenshot to the README.
