import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_outputs_exist_and_reconcile():
    summary = json.loads((ROOT / "reports" / "summary.json").read_text())
    clean = pd.read_csv(ROOT / "data" / "claims_clean.csv")
    quarantine = pd.read_csv(ROOT / "reports" / "quarantine.csv")
    assert summary["clean_records"] == len(clean)
    assert summary["quarantined_records"] == len(quarantine)
    assert clean.claim_id.is_unique
    assert (clean.paid_amount >= 0).all()
    assert (clean.allowed_amount <= clean.billed_amount).all()
    assert clean.member_id.notna().all() and clean.provider_id.notna().all()
    print("All pipeline tests passed.")


if __name__ == "__main__":
    test_outputs_exist_and_reconcile()
