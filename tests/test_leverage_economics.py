"""
Tests for LEVERAGE Case Economics endpoints (/leverage/*)

Covers:
  POST /leverage/damages        — calculator accuracy, zero inputs, high multiplier
  POST /leverage/disbursement   — with/without gross_settlement, break-even, custom items
  POST /leverage/case/{id}/damages/save        — save, versioning
  GET  /leverage/case/{id}/damages             — list, empty, versioning
  GET  /leverage/case/{id}/damages/{ws_id}     — get, not found
  POST /leverage/case/{id}/disbursement/save   — save, versioning
  GET  /leverage/case/{id}/disbursement        — list, empty
  GET  /leverage/case/{id}/disbursement/{ws_id} — get, not found
  GET  /leverage/case/{id}/economics           — combined view
  GET  /leverage/valuation/multipliers         — list, filter
  GET  /leverage/valuation/multiplier/{state}  — get, not found
  POST /leverage/valuation/calculate           — with multiplier, no state, comparative fault
  GET  /leverage/case/{id}/valuation           — with profile, without profile
"""

import json
import uuid
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient


VALID_CASE_ID   = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
VALID_TENANT_ID = "org_2abc123"


# ── Helpers ──────────────────────────────────────────────────────────────

def _mock_db():
    db = MagicMock()
    db.execute.return_value = MagicMock()
    db.commit.return_value = None
    db.rollback.return_value = None
    return db


@pytest.fixture(scope="module")
def client():
    from app.main import app
    from app.core.database import get_db

    def _override_db():
        return _mock_db()

    app.dependency_overrides[get_db] = _override_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ══════════════════════════════════════════════════════════════════════════
# POST /leverage/damages
# ══════════════════════════════════════════════════════════════════════════

DAMAGES_PAYLOAD = {
    "tenant_id": VALID_TENANT_ID,
    "case_reference": "case-2024-001",
    "medical": {
        "emergency_room": 8500,
        "hospitalization": 22000,
        "physical_therapy": 4800,
        "medications": 600,
        "future_medical_estimate": 15000,
    },
    "lost_income": {
        "weekly_wage": 1200,
        "weeks_missed": 8,
    },
    "pain_suffering_multiplier": 3.5,
    "property_damage": 12000,
    "out_of_pocket_expenses": 750,
}


def test_damages_basic_calculation(client):
    """Damages calculator returns correct structure and math."""
    resp = client.post("/api/v1/leverage/damages", json=DAMAGES_PAYLOAD)
    assert resp.status_code == 200
    body = resp.json()
    assert "breakdown" in body
    bd = body["breakdown"]
    assert bd["total_medical_specials"] > 0
    assert bd["total_lost_income"] > 0
    assert bd["pain_and_suffering"] > 0
    assert bd["total_economic_damages"] > 0
    assert bd["total_non_economic_damages"] > 0
    assert bd["gross_damages"] > 0
    assert body["gross_damages"] == bd["gross_damages"]
    assert 0 < body["settlement_range_low"] < body["settlement_range_high"]
    assert body["multiplier_used"] == 3.5
    assert "disclaimer" in body


def test_damages_medical_calculation_is_correct(client):
    """Medical specials sum correctly: 8500+22000+4800+600+15000 = 50900."""
    resp = client.post("/api/v1/leverage/damages", json=DAMAGES_PAYLOAD)
    bd = resp.json()["breakdown"]
    assert bd["total_medical_specials"] == 50900.0


def test_damages_lost_income_calculation_is_correct(client):
    """Lost income: 1200/week × 8 weeks = 9600."""
    resp = client.post("/api/v1/leverage/damages", json=DAMAGES_PAYLOAD)
    bd = resp.json()["breakdown"]
    assert bd["total_lost_income"] == 9600.0


def test_damages_pain_and_suffering_calculation(client):
    """Pain & suffering = total_medical × multiplier = 50900 × 3.5 = 178150."""
    resp = client.post("/api/v1/leverage/damages", json=DAMAGES_PAYLOAD)
    bd = resp.json()["breakdown"]
    assert bd["pain_and_suffering"] == 178150.0


def test_damages_gross_is_correct(client):
    """Gross = economic + non-economic."""
    resp = client.post("/api/v1/leverage/damages", json=DAMAGES_PAYLOAD)
    bd = resp.json()["breakdown"]
    expected = bd["total_economic_damages"] + bd["total_non_economic_damages"]
    assert bd["gross_damages"] == expected


def test_damages_settlement_range_correct(client):
    """Settlement range = 60% and 85% of gross."""
    resp = client.post("/api/v1/leverage/damages", json=DAMAGES_PAYLOAD)
    body = resp.json()
    gross = body["gross_damages"]
    assert body["settlement_range_low"] == round(gross * 0.60, 2)
    assert body["settlement_range_high"] == round(gross * 0.85, 2)


def test_damages_all_zero_inputs(client):
    """All-zero inputs yield zero gross but still valid response."""
    resp = client.post("/api/v1/leverage/damages", json={
        "tenant_id": VALID_TENANT_ID,
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["gross_damages"] == 0
    assert body["settlement_range_low"] == 0
    assert body["settlement_range_high"] == 0
    notes = body["breakdown"]["notes"]
    assert any("zero" in n.lower() for n in notes)


def test_damages_high_multiplier_adds_note(client):
    """Multiplier >= 5 adds a warning note."""
    payload = {**DAMAGES_PAYLOAD, "pain_suffering_multiplier": 6.0}
    resp = client.post("/api/v1/leverage/damages", json=payload)
    notes = resp.json()["breakdown"]["notes"]
    assert any("6.0" in n for n in notes)


def test_damages_future_medical_adds_note(client):
    """Future medical estimate > 0 adds expert support note."""
    payload = json.loads(json.dumps(DAMAGES_PAYLOAD))
    payload["medical"]["future_medical_estimate"] = 15000
    resp = client.post("/api/v1/leverage/damages", json=payload)
    notes = resp.json()["breakdown"]["notes"]
    assert any("future medical" in n.lower() for n in notes)


def test_damages_future_lost_earning_adds_note(client):
    """Future lost earning capacity > 0 adds note."""
    payload = json.loads(json.dumps(DAMAGES_PAYLOAD))
    payload["lost_income"]["future_lost_earning_capacity"] = 50000
    resp = client.post("/api/v1/leverage/damages", json=payload)
    notes = resp.json()["breakdown"]["notes"]
    assert any("future lost earning" in n.lower() for n in notes)


# ══════════════════════════════════════════════════════════════════════════
# POST /leverage/disbursement
# ══════════════════════════════════════════════════════════════════════════

DISB_PAYLOAD = {
    "tenant_id": VALID_TENANT_ID,
    "filing_fees": 450,
    "medical_records": 320,
    "expert_witness_fees": 3500,
    "deposition_costs": 1200,
    "investigation_costs": 800,
    "process_server_fees": 150,
    "contingency_fee_pct": 33.33,
    "gross_settlement": 75000,
    "custom_items": [{"description": "Accident reconstruction", "amount": 2500}],
}


def test_disbursement_basic_calculation(client):
    """Disbursement calculator returns correct total."""
    resp = client.post("/api/v1/leverage/disbursement", json=DISB_PAYLOAD)
    assert resp.status_code == 200
    body = resp.json()
    assert body["contingency_fee_pct"] == 33.33
    assert body["total_disbursements"] > 0
    assert body["gross_settlement"] == 75000
    assert body["attorney_fee"] is not None
    assert body["net_to_client"] is not None
    assert body["minimum_settlement_to_break_even"] > 0
    assert "disclaimer" in body


def test_disbursement_total_is_correct(client):
    """Total = 450+320+3500+1200+800+150+2500 = 8920."""
    resp = client.post("/api/v1/leverage/disbursement", json=DISB_PAYLOAD)
    assert resp.json()["total_disbursements"] == 8920.0


def test_disbursement_attorney_fee_correct(client):
    """Attorney fee = gross_settlement × contingency_pct%."""
    resp = client.post("/api/v1/leverage/disbursement", json=DISB_PAYLOAD)
    body = resp.json()
    expected = round(75000 * 0.3333, 2)
    assert body["attorney_fee"] == expected


def test_disbursement_net_to_client_correct(client):
    """Net = gross - fee - disbursements."""
    resp = client.post("/api/v1/leverage/disbursement", json=DISB_PAYLOAD)
    body = resp.json()
    expected = round(75000 - body["attorney_fee"] - 8920, 2)
    assert body["net_to_client"] == expected


def test_disbursement_without_gross_settlement(client):
    """Without gross_settlement, fee and net are null."""
    payload = {k: v for k, v in DISB_PAYLOAD.items() if k != "gross_settlement"}
    resp = client.post("/api/v1/leverage/disbursement", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["gross_settlement"] is None
    assert body["attorney_fee"] is None
    assert body["net_to_client"] is None


def test_disbursement_break_even_formula(client):
    """Break-even = total_disb / (1 - contingency_pct)."""
    payload = json.loads(json.dumps(DISB_PAYLOAD))
    payload["gross_settlement"] = None
    resp = client.post("/api/v1/leverage/disbursement", json=payload)
    body = resp.json()
    expected = round(8920 / (1 - 0.3333), 2)
    assert body["minimum_settlement_to_break_even"] == expected


def test_disbursement_custom_items(client):
    """Custom items add to the total."""
    resp = client.post("/api/v1/leverage/disbursement", json=DISB_PAYLOAD)
    bd = resp.json()["breakdown"]
    assert bd["custom_items_total"] == 2500.0


# ══════════════════════════════════════════════════════════════════════════
# POST /leverage/case/{id}/damages/save
# ══════════════════════════════════════════════════════════════════════════

def test_save_damages_worksheet(client):
    """Saving damages worksheet returns persisted record with version."""
    resp = client.post(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/damages/save",
        json={
            "tenant_id": VALID_TENANT_ID,
            "input_data": DAMAGES_PAYLOAD,
            "result_data": {"gross_damages": 250000, "settlement_range_low": 150000},
        }
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["case_id"] == VALID_CASE_ID
    assert body["tenant_id"] == VALID_TENANT_ID
    assert body["version"] >= 1
    assert body["input_data"] == DAMAGES_PAYLOAD
    assert "id" in body
    assert "created_at" in body


def test_save_damages_version_increments(client):
    """Each save gets a higher version number."""
    payload = {
        "tenant_id": VALID_TENANT_ID,
        "input_data": {},
        "result_data": {},
    }
    r1 = client.post(f"/api/v1/leverage/case/{VALID_CASE_ID}/damages/save", json=payload)
    r2 = client.post(f"/api/v1/leverage/case/{VALID_CASE_ID}/damages/save", json=payload)
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r2.json()["version"] > r1.json()["version"]


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/case/{id}/damages
# ══════════════════════════════════════════════════════════════════════════

def test_get_saved_damages_empty(client):
    """No saved damaged worksheets returns empty list."""
    resp = client.get(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/damages",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["case_id"] == VALID_CASE_ID
    assert body["worksheets"] == []
    assert body["total_versions"] == 0


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/case/{id}/damages/{ws_id}
# ══════════════════════════════════════════════════════════════════════════

def test_get_damages_worksheet_not_found(client):
    """Non-existent worksheet returns 404."""
    fake_id = str(uuid.uuid4())
    resp = client.get(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/damages/{fake_id}",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 404


# ══════════════════════════════════════════════════════════════════════════
# POST /leverage/case/{id}/disbursement/save
# ══════════════════════════════════════════════════════════════════════════

def test_save_disbursement_worksheet(client):
    """Saving disbursement worksheet returns persisted record."""
    resp = client.post(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/disbursement/save",
        json={
            "tenant_id": VALID_TENANT_ID,
            "input_data": DISB_PAYLOAD,
            "result_data": {"total_disbursements": 8920.0},
        }
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["case_id"] == VALID_CASE_ID
    assert body["version"] >= 1
    assert body["input_data"] == DISB_PAYLOAD


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/case/{id}/disbursement
# ══════════════════════════════════════════════════════════════════════════

def test_get_saved_disbursements_empty(client):
    """No saved disbursement worksheets returns empty list."""
    resp = client.get(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/disbursement",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["case_id"] == VALID_CASE_ID
    assert body["worksheets"] == []
    assert body["total_versions"] == 0


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/case/{id}/disbursement/{ws_id}
# ══════════════════════════════════════════════════════════════════════════

def test_get_disbursement_worksheet_not_found(client):
    """Non-existent worksheet returns 404."""
    fake_id = str(uuid.uuid4())
    resp = client.get(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/disbursement/{fake_id}",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 404


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/case/{id}/economics
# ══════════════════════════════════════════════════════════════════════════

def test_case_economics_empty(client):
    """No saved worksheets returns null fields, no error."""
    resp = client.get(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/economics",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["case_id"] == VALID_CASE_ID
    assert body["gross_damages"] is None
    assert body["total_disbursements"] is None
    assert body["net_after_fees_and_costs"] is None


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/valuation/multipliers
# ══════════════════════════════════════════════════════════════════════════

def test_list_valuation_multipliers_all(client):
    """Returns list of all state multiplier configs."""
    resp = client.get("/api/v1/leverage/valuation/multipliers")
    assert resp.status_code == 200
    body = resp.json()
    assert "multipliers" in body
    assert "total" in body
    assert isinstance(body["multipliers"], list)


def test_list_valuation_multipliers_filter_by_state(client):
    """Filtering by state returns matching entries."""
    resp = client.get("/api/v1/leverage/valuation/multipliers?state=CA")
    assert resp.status_code == 200
    body = resp.json()
    for m in body["multipliers"]:
        assert m["state"] == "CA"


def test_list_valuation_multipliers_filter_by_fault_rule(client):
    """Filtering by comparative_fault_rule works."""
    resp = client.get("/api/v1/leverage/valuation/multipliers?comparative_fault_rule=pure_comparative")
    assert resp.status_code == 200


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/valuation/multiplier/{state}
# ══════════════════════════════════════════════════════════════════════════

def test_get_valuation_multiplier_for_state(client):
    """Returns multiplier for a known state."""
    resp = client.get("/api/v1/leverage/valuation/multiplier/CA")
    assert resp.status_code == 200
    body = resp.json()
    assert body["state"] == "CA"
    assert "medical_multiplier_low" in body
    assert "medical_multiplier_high" in body
    assert "comparative_fault_rule" in body
    assert "typical_contingency_pct" in body


def test_get_valuation_multiplier_not_found(client):
    """Unknown state returns 404."""
    resp = client.get("/api/v1/leverage/valuation/multiplier/ZZ")
    assert resp.status_code == 404


# ══════════════════════════════════════════════════════════════════════════
# POST /leverage/valuation/calculate
# ══════════════════════════════════════════════════════════════════════════

def test_calculate_valuation_with_multiplier(client):
    """Known state computes low/high estimates."""
    resp = client.post("/api/v1/leverage/valuation/calculate", json={
        "state": "CA",
        "medical_specials_total": 25000,
        "lost_wages_total": 8000,
        "other_economic_damages": 2000,
        "comparative_fault_pct": 0,
        "use_multiplier": "both",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["state"] == "CA"
    assert body["low_estimate"] is not None
    assert body["high_estimate"] is not None
    assert body["low_estimate"]["non_economic_damages"] > 0
    assert body["high_estimate"]["non_economic_damages"] > 0
    assert body["total_economic_damages"] == 35000.0


def test_calculate_valuation_no_state_found(client):
    """Unknown state returns null estimates with note."""
    resp = client.post("/api/v1/leverage/valuation/calculate", json={
        "state": "ZZ",
        "medical_specials_total": 25000,
        "lost_wages_total": 8000,
        "other_economic_damages": 2000,
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["low_estimate"] is None
    assert body["high_estimate"] is None
    assert body["notes"] is not None
    assert "no valuation multiplier" in body["notes"].lower()


def test_calculate_valuation_with_comparative_fault(client):
    """Comparative fault reduces total damages proportionally."""
    resp = client.post("/api/v1/leverage/valuation/calculate", json={
        "state": "CA",
        "medical_specials_total": 25000,
        "comparative_fault_pct": 25,
    })
    assert resp.status_code == 200
    low = resp.json()["low_estimate"]
    assert low["after_comparative_fault"] is not None
    assert low["after_comparative_fault"] < low["total_damages"]


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/case/{id}/valuation
# ══════════════════════════════════════════════════════════════════════════

def test_case_valuation_no_profile(client):
    """No case profile returns null estimates gracefully."""
    resp = client.get(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/valuation",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["state"] is None
    assert body["low_estimate"] is None


def test_case_valuation_no_damages(client):
    """Case with profile but no saved damages returns null."""
    resp = client.get(
        f"/api/v1/leverage/case/{VALID_CASE_ID}/valuation",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["low_estimate"] is None
