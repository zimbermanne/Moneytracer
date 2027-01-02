import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_ingest.db"
os.environ["MOBILE_INGEST_API_KEY"] = "test-mobile-key-123"

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)


def test_unauthorized_rejected():
    resp = client.post(
        "/api/transactions/ingest",
        json={
            "type": "expense",
            "amount": 15000,
            "currency": "TZS",
            "date": "2027-01-01",
        },
    )
    assert resp.status_code == 401

    resp_bad = client.post(
        "/api/transactions/ingest",
        headers={"Authorization": "Bearer wrong-key"},
        json={
            "type": "expense",
            "amount": 15000,
            "currency": "TZS",
            "date": "2027-01-01",
        },
    )
    assert resp_bad.status_code == 401


def test_validation_rejects_invalid_payload():
    headers = {"Authorization": "Bearer test-mobile-key-123"}
    # amount <= 0
    resp = client.post(
        "/api/transactions/ingest",
        headers=headers,
        json={
            "type": "expense",
            "amount": 0,
            "currency": "TZS",
            "date": "2027-01-01",
        },
    )
    assert resp.status_code == 422

    # missing currency
    resp2 = client.post(
        "/api/transactions/ingest",
        headers=headers,
        json={
            "type": "income",
            "amount": 50.0,
            "date": "2027-01-01",
        },
    )
    assert resp2.status_code == 422


def test_ingest_idempotency_and_summary():
    headers = {"Authorization": "Bearer test-mobile-key-123"}
    payload = {
        "type": "expense",
        "amount": 25000,
        "currency": "TZS",
        "vendor": "Kariakoo Supplies",
        "date": "2027-01-01",
        "category": "Inventory",
        "business_tag": "main_shop",
        "notes": "Receipt #42",
        "source": "android_ocr",
        "client_tx_id": "11111111-2222-3333-4444-555555555555",
    }

    r1 = client.post("/api/transactions/ingest", headers=headers, json=payload)
    assert r1.status_code == 201, r1.text
    d1 = r1.json()
    assert d1["idempotent_replay"] is False
    assert d1["currency"] == "TZS"
    assert d1["amount"] == 25000

    # Replay with same client_tx_id
    r2 = client.post("/api/transactions/ingest", headers=headers, json=payload)
    assert r2.status_code == 201, r2.text
    d2 = r2.json()
    assert d2["id"] == d1["id"]
    assert d2["idempotent_replay"] is True

    # Summary endpoint
    rs = client.get("/api/transactions/summary?days=90", headers=headers)
    assert rs.status_code == 200, rs.text
    summary = rs.json()
    assert summary["count"] >= 1
    assert "Inventory" in summary["totals_by_category"]
    assert "main_shop" in summary["totals_by_business_tag"]
    assert len(summary["recent_entries"]) >= 1
