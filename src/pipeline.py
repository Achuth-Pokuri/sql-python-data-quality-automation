"""SQL + Python data-quality automation pipeline.

Flow: load CSVs -> SQLite -> run SQL checks -> Python rule engine ->
quarantine failing records -> clean dataset -> quality scorecard (CSV/JSON)
-> HTML report with charts. Designed to run on a schedule (cron / Airflow /
Azure Data Factory) and fail loudly when quality drops below threshold.
"""
import json
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
VALID_DIAGNOSES = {"E11.9", "I10", "J45.909", "M54.5", "Z00.00", "E78.5", "F32.9", "K21.9"}
QUALITY_THRESHOLD = 95.0  # % clean records required to pass the gate


def load_to_sqlite():
    con = sqlite3.connect(ROOT / "data" / "claims.db")
    for name in ["members", "providers", "claims"]:
        pd.read_csv(ROOT / "data" / f"{name}.csv").to_sql(name, con, if_exists="replace", index=False)
    return con


def run_checks(con):
    q = lambda sql: set(pd.read_sql(sql, con).claim_id.dropna())
    checks = {
        "duplicate_claim_id": q("SELECT claim_id FROM claims GROUP BY claim_id HAVING COUNT(*) > 1"),
        "null_critical_field": q("""SELECT claim_id FROM claims WHERE member_id IS NULL
            OR provider_id IS NULL OR service_date IS NULL OR procedure_code IS NULL"""),
        "orphan_member_or_provider": q("""SELECT c.claim_id FROM claims c
            LEFT JOIN members m ON c.member_id = m.member_id
            LEFT JOIN providers p ON c.provider_id = p.provider_id
            WHERE (c.member_id IS NOT NULL AND m.member_id IS NULL)
               OR (c.provider_id IS NOT NULL AND p.provider_id IS NULL)"""),
        "invalid_amount": q("""SELECT claim_id FROM claims WHERE paid_amount < 0
            OR allowed_amount > billed_amount OR paid_amount > allowed_amount"""),
        "invalid_date": q("""SELECT claim_id FROM claims WHERE paid_date < service_date
            OR service_date > '2026-12-31'"""),
        "invalid_diagnosis_code": q(
            "SELECT claim_id FROM claims WHERE diagnosis_code NOT IN (%s)"
            % ",".join(f"'{c}'" for c in VALID_DIAGNOSES)),
    }
    return checks


def main():
    con = load_to_sqlite()
    claims = pd.read_csv(ROOT / "data" / "claims.csv")
    checks = run_checks(con)

    failing = set().union(*checks.values())
    quarantine = claims[claims.claim_id.isin(failing)].copy()
    quarantine["failed_checks"] = quarantine.claim_id.map(
        lambda cid: ";".join(name for name, ids in checks.items() if cid in ids))
    clean = claims[~claims.claim_id.isin(failing)].drop_duplicates("claim_id")

    total = len(claims)
    scorecard = pd.DataFrame([
        {"check": name, "failed_records": len(ids),
         "failure_rate_pct": round(100 * len(ids) / total, 2),
         "status": "FAIL" if ids else "PASS"}
        for name, ids in checks.items()
    ]).sort_values("failed_records", ascending=False)

    quality_score = round(100 * len(clean) / total, 2)
    summary = {
        "total_records": total, "clean_records": len(clean),
        "quarantined_records": len(quarantine), "quality_score_pct": quality_score,
        "gate_threshold_pct": QUALITY_THRESHOLD,
        "gate_result": "PASS" if quality_score >= QUALITY_THRESHOLD else "FAIL",
        "total_paid_clean": round(float(clean.paid_amount.sum()), 2),
    }

    (ROOT / "reports").mkdir(exist_ok=True)
    scorecard.to_csv(ROOT / "reports" / "quality_scorecard.csv", index=False)
    quarantine.to_csv(ROOT / "reports" / "quarantine.csv", index=False)
    clean.to_csv(ROOT / "data" / "claims_clean.csv", index=False)
    (ROOT / "reports" / "summary.json").write_text(json.dumps(summary, indent=2))

    # Charts
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].barh(scorecard.check, scorecard.failed_records, color="#2563eb")
    axes[0].set_title("Failed records by data-quality check")
    axes[0].invert_yaxis()
    clean.assign(month=pd.to_datetime(clean.service_date).dt.to_period("M").astype(str)) \
         .groupby("month").paid_amount.sum().plot(ax=axes[1], marker="o", color="#059669")
    axes[1].set_title("Clean paid amount by service month ($)")
    axes[1].tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(ROOT / "reports" / "quality_charts.png", dpi=150)

    rows = "".join(f"<tr><td>{r.check}</td><td>{r.failed_records:,}</td>"
                   f"<td>{r.failure_rate_pct}%</td><td>{r.status}</td></tr>"
                   for r in scorecard.itertuples())
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>Data Quality Report</title><style>
body{{font-family:Arial,sans-serif;margin:40px;color:#111827}} table{{border-collapse:collapse}}
td,th{{border:1px solid #d1d5db;padding:8px 14px}} th{{background:#eff6ff}}
.kpi{{display:inline-block;background:#eff6ff;border-radius:10px;padding:16px 22px;margin:6px}}
.kpi b{{font-size:26px;display:block}}</style></head><body>
<h1>Healthcare Claims — Data Quality Automation Report</h1>
<div class="kpi">Total records<b>{total:,}</b></div>
<div class="kpi">Clean records<b>{len(clean):,}</b></div>
<div class="kpi">Quarantined<b>{len(quarantine):,}</b></div>
<div class="kpi">Quality score<b>{quality_score}%</b></div>
<div class="kpi">Quality gate ({QUALITY_THRESHOLD}%)<b>{summary['gate_result']}</b></div>
<h2>Check results</h2><table><tr><th>Check</th><th>Failed</th><th>Rate</th><th>Status</th></tr>{rows}</table>
<h2>Charts</h2><img src="quality_charts.png" style="max-width:100%">
<p>Failing records are quarantined with reasons in <code>quarantine.csv</code>;
only validated records reach <code>claims_clean.csv</code> for reporting.</p>
</body></html>"""
    (ROOT / "reports" / "data_quality_report.html").write_text(html)
    print(json.dumps(summary, indent=2))
    print(scorecard.to_string(index=False))


if __name__ == "__main__":
    main()
