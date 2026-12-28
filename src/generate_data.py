"""Generate synthetic healthcare claims data with realistic quality issues.

No real PHI is used. The dataset intentionally contains duplicates, nulls,
invalid amounts/dates, orphan keys and invalid codes so the data-quality
pipeline has real defects to detect, quarantine and report.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
random.seed(42)

STATES = ["NH", "MA", "NY", "NJ", "CT", "PA", "TX", "CA", "FL", "IL"]
SPECIALTIES = ["Cardiology", "Primary Care", "Orthopedics", "Oncology", "Radiology", "Pharmacy"]
DIAGNOSES = ["E11.9", "I10", "J45.909", "M54.5", "Z00.00", "E78.5", "F32.9", "K21.9"]
PROCEDURES = ["99213", "99214", "93000", "71046", "80053", "85025", "97110", "36415"]


def main(n_members=3000, n_providers=400, n_claims=25000):
    members = pd.DataFrame({
        "member_id": [f"M{i:06d}" for i in range(1, n_members + 1)],
        "age": [random.randint(1, 90) for _ in range(n_members)],
        "gender": [random.choice(["F", "M"]) for _ in range(n_members)],
        "state": [random.choice(STATES) for _ in range(n_members)],
        "plan_type": [random.choice(["PPO", "HMO", "EPO", "HDHP"]) for _ in range(n_members)],
        "enrollment_start": [date(2024, 1, 1) + timedelta(days=random.randint(0, 365)) for _ in range(n_members)],
    })
    providers = pd.DataFrame({
        "provider_id": [f"P{i:05d}" for i in range(1, n_providers + 1)],
        "provider_name": [f"Provider {i}" for i in range(1, n_providers + 1)],
        "specialty": [random.choice(SPECIALTIES) for _ in range(n_providers)],
        "state": [random.choice(STATES) for _ in range(n_providers)],
        "npi": [str(random.randint(1000000000, 1999999999)) for _ in range(n_providers)],
    })

    rows = []
    start = date(2025, 1, 1)
    for i in range(1, n_claims + 1):
        billed = round(random.lognormvariate(6.2, 0.9), 2)
        allowed = round(billed * random.uniform(0.45, 0.9), 2)
        paid = round(allowed * random.uniform(0.7, 1.0), 2)
        service = start + timedelta(days=random.randint(0, 330))
        rows.append({
            "claim_id": f"C{i:07d}",
            "member_id": random.choice(members.member_id),
            "provider_id": random.choice(providers.provider_id),
            "service_date": service,
            "paid_date": service + timedelta(days=random.randint(7, 60)),
            "diagnosis_code": random.choice(DIAGNOSES),
            "procedure_code": random.choice(PROCEDURES),
            "billed_amount": billed,
            "allowed_amount": allowed,
            "paid_amount": paid,
            "claim_status": random.choice(["PAID", "PAID", "PAID", "DENIED", "PENDING"]),
        })
    claims = pd.DataFrame(rows)

    # --- Inject realistic defects (documented, reproducible) ---
    claims.loc[claims.sample(180, random_state=1).index, "member_id"] = None          # null keys
    claims.loc[claims.sample(120, random_state=2).index, "provider_id"] = "P99999"    # orphan providers
    claims.loc[claims.sample(90, random_state=3).index, "member_id"] = "M999999"      # orphan members
    claims.loc[claims.sample(110, random_state=4).index, "paid_amount"] = -50.0       # negative paid
    claims.loc[claims.sample(70, random_state=5).index, "allowed_amount"] = 999999.0  # allowed > billed
    claims.loc[claims.sample(60, random_state=6).index, "diagnosis_code"] = "INVALID" # invalid ICD-10
    claims.loc[claims.sample(50, random_state=7).index, "procedure_code"] = None      # null procedure
    idx = claims.sample(80, random_state=8).index                                     # paid before service
    claims.loc[idx, "paid_date"] = claims.loc[idx, "service_date"] - timedelta(days=10)
    idx = claims.sample(40, random_state=9).index                                     # future service dates
    claims.loc[idx, "service_date"] = date(2027, 6, 1)
    claims = pd.concat([claims, claims.sample(250, random_state=10)], ignore_index=True)  # duplicates

    for name, df in [("members", members), ("providers", providers), ("claims", claims)]:
        df.to_csv(ROOT / "data" / f"{name}.csv", index=False)
        print(f"{name}: {len(df):,} rows -> data/{name}.csv")


if __name__ == "__main__":
    main()
