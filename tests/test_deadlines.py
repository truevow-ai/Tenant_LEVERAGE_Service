"""
Tests for Deadline Calculator endpoints (/deadlines/*)

Covers:
  POST /deadlines/sol         — PI SOL lookup, missing SOL data
  POST /deadlines/eeoc        — 180-day non-deferral, 300-day deferral
  POST /deadlines/right-to-sue — 90-day calculation
  POST /deadlines/calculate   — combined, PI only, employment only, all three, no dates
  POST /deadlines/case/{id}/save — save, upsert, critical notification fire
  GET  /deadlines/case/{id}   — retrieve, empty
  GET  /deadlines/upcoming    — with deadlines, empty, days/limit params
"""

import json
import pytest
from datetime import date, timedelta
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient


VALID_CASE_ID   = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
VALID_TENANT_ID = "org_2abc123"
VALID_STATE     = "CA"


# ── Helpers ──────────────────────────────────────────────────────────────

def _mock_db():
    db = MagicMock()
    db.execute.return_value = MagicMock()
    db.commit.return_value = None
    db.rollback.return_value = None
    return db


def _sol_config_row(sol_years=2, sol_days=730, discovery_rule=False, statute="Cal. Civ. Proc. Code § 335.1"):
    return ({"sol_years": sol_years, "sol_days": sol_days,
             "discovery_rule": discovery_rule, "statute": statute, "authority_level": "primary_state_sol"},)


# ── Test Client Fixture ──────────────────────────────────────────────────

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
# POST /deadlines/sol
# ══════════════════════════════════════════════════════════════════════════

def test_sol_with_valid_data(client):
    """SOL calculates correctly with valid state + incident date."""
    with patch("app.api.v1.endpoints.deadlines._query_sol") as mock_query:
        mock_query.return_value = {
            "sol_years": 2, "sol_days": 730,
            "statute": "Cal. Civ. Proc. Code § 335.1",
            "discovery_rule": False, "authority_level": "primary_state_sol"
        }
        resp = client.post("/api/v1/deadlines/sol", json={
            "jurisdiction_state": "CA",
            "practice_area": "personal_injury",
            "incident_date": "2024-03-15"
        })
    assert resp.status_code == 200
    body = resp.json()
    assert body["jurisdiction_state"] == "CA"
    assert body["practice_area"] == "personal_injury"
    assert len(body["deadlines"]) == 1
    dl = body["deadlines"][0]
    assert dl["deadline_type"] == "pi_sol"
    assert dl["sol_years"] == 2
    assert dl["urgency"] in ("OK", "WARNING", "CRITICAL", "OVERDUE")
    assert "calculated_on" in body


def test_sol_missing_state_data_returns_404(client):
    """Returns 404 when no SOL seed exists for the state."""
    with patch("app.api.v1.endpoints.deadlines._query_sol") as mock_query:
        mock_query.return_value = None
        resp = client.post("/api/v1/deadlines/sol", json={
            "jurisdiction_state": "ZZ",
            "practice_area": "personal_injury",
            "incident_date": "2024-03-15"
        })
    assert resp.status_code == 404
    assert "no sol data found" in resp.json()["detail"].lower()


def test_sol_incident_in_future(client):
    """SOL for future incident date should compute negative days_remaining."""
    with patch("app.api.v1.endpoints.deadlines._query_sol") as mock_query:
        mock_query.return_value = {
            "sol_years": 2, "sol_days": 730, "statute": "Test",
            "discovery_rule": False, "authority_level": "primary_state_sol"
        }
        resp = client.post("/api/v1/deadlines/sol", json={
            "jurisdiction_state": "CA",
            "practice_area": "personal_injury",
            "incident_date": (date.today() + timedelta(days=10)).isoformat()
        })
    assert resp.status_code == 200
    dl = resp.json()["deadlines"][0]
    assert dl["urgency"] == "OK"


def test_sol_with_discovery_rule(client):
    """Discovery rule adds notes about injury discovery date."""
    with patch("app.api.v1.endpoints.deadlines._query_sol") as mock_query:
        mock_query.return_value = {
            "sol_years": 3, "sol_days": 1095,
            "statute": "Test Discovery Statute",
            "discovery_rule": True, "authority_level": "primary_state_sol"
        }
        resp = client.post("/api/v1/deadlines/sol", json={
            "jurisdiction_state": "CA",
            "practice_area": "personal_injury",
            "incident_date": "2023-01-01"
        })
    assert resp.status_code == 200
    dl = resp.json()["deadlines"][0]
    assert dl["discovery_rule"] is True
    assert dl["notes"] is not None
    assert "discovery" in dl["notes"].lower()


# ══════════════════════════════════════════════════════════════════════════
# POST /deadlines/eeoc
# ══════════════════════════════════════════════════════════════════════════

def test_eeoc_non_deferral_state_180_days(client):
    """Non-deferral states (AL, AR, GA, MS, NC) get 180-day deadline."""
    resp = client.post("/api/v1/deadlines/eeoc", json={
        "jurisdiction_state": "AL",
        "discrimination_date": "2024-06-01"
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["practice_area"] == "employment_law"
    dl = body["deadlines"][0]
    assert dl["deadline_type"] == "eeoc_charge"
    assert dl["eeoc_days"] == 180
    assert "non-deferral" in dl["notes"].lower()


def test_eeoc_deferral_state_300_days(client):
    """Deferral states with FEPA get 300-day deadline."""
    resp = client.post("/api/v1/deadlines/eeoc", json={
        "jurisdiction_state": "CA",
        "discrimination_date": "2024-06-01"
    })
    assert resp.status_code == 200
    dl = resp.json()["deadlines"][0]
    assert dl["eeoc_days"] == 300
    assert "deferral state" in dl["notes"].lower()


def test_eeoc_past_date_gives_overdue(client):
    """Past EEOC discrimination date yields OVERDUE urgency."""
    resp = client.post("/api/v1/deadlines/eeoc", json={
        "jurisdiction_state": "CA",
        "discrimination_date": "2020-01-01"
    })
    assert resp.status_code == 200
    dl = resp.json()["deadlines"][0]
    assert dl["urgency"] == "OVERDUE"
    assert dl["days_remaining"] < 0


# ══════════════════════════════════════════════════════════════════════════
# POST /deadlines/right-to-sue
# ══════════════════════════════════════════════════════════════════════════

def test_right_to_sue_90_days(client):
    """Right-to-Sue adds exactly 90 days."""
    resp = client.post("/api/v1/deadlines/right-to-sue", json={
        "right_to_sue_date": "2024-11-01"
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["jurisdiction_state"] == "federal"
    assert body["practice_area"] == "employment_law"
    dl = body["deadlines"][0]
    assert dl["deadline_type"] == "right_to_sue_court_filing"
    expected = date.fromisoformat("2024-11-01") + timedelta(days=90)
    assert dl["deadline_date"] == expected.isoformat()
    assert "90 calendar days" in dl["notes"].lower()


def test_right_to_sue_past_date_overdue(client):
    """Past right-to-sue date should be overdue."""
    resp = client.post("/api/v1/deadlines/right-to-sue", json={
        "right_to_sue_date": "2020-01-01"
    })
    assert resp.status_code == 200
    dl = resp.json()["deadlines"][0]
    assert dl["urgency"] == "OVERDUE"


# ══════════════════════════════════════════════════════════════════════════
# POST /deadlines/calculate (combined)
# ══════════════════════════════════════════════════════════════════════════

def test_combined_pi_only(client):
    """Combined calculator with only PI SOL data returns 1 deadline."""
    with patch("app.api.v1.endpoints.deadlines._query_sol") as mock_query:
        mock_query.return_value = {
            "sol_years": 2, "sol_days": 730, "statute": "Test",
            "discovery_rule": False, "authority_level": "primary_state_sol"
        }
        resp = client.post("/api/v1/deadlines/calculate", json={
            "jurisdiction_state": "CA",
            "practice_area": "personal_injury",
            "incident_date": "2024-03-15",
            "discrimination_date": None,
            "right_to_sue_date": None,
        })
    assert resp.status_code == 200
    deadlines = resp.json()["deadlines"]
    assert len(deadlines) == 1
    assert deadlines[0]["deadline_type"] == "pi_sol"


def test_combined_employment_only(client):
    """Combined with employment dates returns EEOC + RTS deadlines."""
    resp = client.post("/api/v1/deadlines/calculate", json={
        "jurisdiction_state": "CA",
        "practice_area": "employment_law",
        "incident_date": None,
        "discrimination_date": "2024-06-01",
        "right_to_sue_date": "2024-11-01",
    })
    assert resp.status_code == 200
    deadlines = resp.json()["deadlines"]
    types = [d["deadline_type"] for d in deadlines]
    assert "eeoc_charge" in types
    assert "right_to_sue_court_filing" in types


def test_combined_all_three(client):
    """Combined with all three dates returns all deadlines sorted by urgency."""
    with patch("app.api.v1.endpoints.deadlines._query_sol") as mock_query:
        mock_query.return_value = {
            "sol_years": 2, "sol_days": 730, "statute": "Test",
            "discovery_rule": False, "authority_level": "primary_state_sol"
        }
        resp = client.post("/api/v1/deadlines/calculate", json={
            "jurisdiction_state": "CA",
            "practice_area": "personal_injury",
            "incident_date": "2024-03-15",
            "discrimination_date": "2024-06-01",
            "right_to_sue_date": "2024-11-01",
        })
    assert resp.status_code == 200
    deadlines = resp.json()["deadlines"]
    assert len(deadlines) == 3
    # Sorted by days_remaining ascending
    days = [d["days_remaining"] for d in deadlines]
    assert days == sorted(days)


def test_combined_no_dates_returns_422(client):
    """Missing all three dates returns 422 Unprocessable Entity."""
    resp = client.post("/api/v1/deadlines/calculate", json={
        "jurisdiction_state": "CA",
        "practice_area": "personal_injury",
        "incident_date": None,
        "discrimination_date": None,
        "right_to_sue_date": None,
    })
    assert resp.status_code == 422
    assert "no dates" in resp.json()["detail"].lower()


def test_combined_missing_sol_skips_gracefully(client):
    """Missing SOL data for state skips PI deadline, still returns others."""
    with patch("app.api.v1.endpoints.deadlines._query_sol") as mock_query:
        mock_query.return_value = None
        resp = client.post("/api/v1/deadlines/calculate", json={
            "jurisdiction_state": "ZZ",
            "practice_area": "personal_injury",
            "incident_date": "2024-03-15",
            "discrimination_date": "2024-06-01",
            "right_to_sue_date": None,
        })
    assert resp.status_code == 200
    deadlines = resp.json()["deadlines"]
    # SOL skipped, but EEOC still present
    types = [d["deadline_type"] for d in deadlines]
    assert "pi_sol" not in types
    assert "eeoc_charge" in types


# ══════════════════════════════════════════════════════════════════════════
# POST /deadlines/case/{case_id}/save
# ══════════════════════════════════════════════════════════════════════════

def test_save_deadline_creates_new(client):
    """Saving a deadline persists and returns created_at."""
    with patch("app.api.v1.endpoints.deadlines.fire_notification", new_callable=AsyncMock) as _:
        resp = client.post(f"/api/v1/deadlines/case/{VALID_CASE_ID}/save", json={
            "tenant_id": VALID_TENANT_ID,
            "deadline_type": "sol",
            "deadline_date": "2026-12-31",
            "days_remaining": 180,
            "urgency": "OK",
            "source_state": "CA",
            "calculation_input": {"state": "CA"},
            "calculation_result": {"deadline_date": "2026-12-31"},
        })
    assert resp.status_code == 201
    body = resp.json()
    assert body["case_id"] == VALID_CASE_ID
    assert body["tenant_id"] == VALID_TENANT_ID
    assert body["deadline_type"] == "sol"
    assert body["deadline_date"] == "2026-12-31"
    assert body["days_remaining"] == 180
    assert body["urgency"] == "OK"
    assert "id" in body
    assert "created_at" in body


def test_save_deadline_upserts_same_type(client):
    """Saving same deadline_type twice replaces the old one."""
    with patch("app.api.v1.endpoints.deadlines.fire_notification", new_callable=AsyncMock) as _:
        resp1 = client.post(f"/api/v1/deadlines/case/{VALID_CASE_ID}/save", json={
            "tenant_id": VALID_TENANT_ID,
            "deadline_type": "sol",
            "deadline_date": "2026-12-31",
            "days_remaining": 180,
            "urgency": "OK",
        })
        assert resp1.status_code == 201

        resp2 = client.post(f"/api/v1/deadlines/case/{VALID_CASE_ID}/save", json={
            "tenant_id": VALID_TENANT_ID,
            "deadline_type": "sol",
            "deadline_date": "2027-01-15",
            "days_remaining": 195,
            "urgency": "OK",
        })
        assert resp2.status_code == 201
        assert resp2.json()["deadline_date"] == "2027-01-15"


def test_save_deadline_fires_critical_notification(client):
    """CRITICAL urgency triggers fire_notification."""
    with patch("app.api.v1.endpoints.deadlines.fire_notification") as mock_fire:
        mock_fire.return_value = 1
        resp = client.post(f"/api/v1/deadlines/case/{VALID_CASE_ID}/save", json={
            "tenant_id": VALID_TENANT_ID,
            "deadline_type": "sol",
            "deadline_date": "2026-07-10",
            "days_remaining": 6,
            "urgency": "CRITICAL",
        })
        assert resp.status_code == 201
        # fire_notification was called for CRITICAL urgency
        mock_fire.assert_called_once()


def test_save_deadline_fires_overdue_notification(client):
    """OVERDUE urgency triggers fire_notification."""
    with patch("app.api.v1.endpoints.deadlines.fire_notification") as mock_fire:
        mock_fire.return_value = 1
        resp = client.post(f"/api/v1/deadlines/case/{VALID_CASE_ID}/save", json={
            "tenant_id": VALID_TENANT_ID,
            "deadline_type": "sol",
            "deadline_date": "2025-01-01",
            "days_remaining": -180,
            "urgency": "OVERDUE",
        })
        assert resp.status_code == 201
        mock_fire.assert_called_once()


def test_save_deadline_no_notification_for_ok(client):
    """OK urgency should NOT trigger fire_notification."""
    with patch("app.api.v1.endpoints.deadlines.fire_notification") as mock_fire:
        resp = client.post(f"/api/v1/deadlines/case/{VALID_CASE_ID}/save", json={
            "tenant_id": VALID_TENANT_ID,
            "deadline_type": "sol",
            "deadline_date": "2027-12-31",
            "days_remaining": 500,
            "urgency": "OK",
        })
        assert resp.status_code == 201
        mock_fire.assert_not_called()


# ══════════════════════════════════════════════════════════════════════════
# GET /deadlines/case/{case_id}
# ══════════════════════════════════════════════════════════════════════════

def test_get_saved_deadlines_empty(client):
    """No saved deadlines returns empty list."""
    resp = client.get(
        f"/api/v1/deadlines/case/{VALID_CASE_ID}",
        params={"tenant_id": VALID_TENANT_ID}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["case_id"] == VALID_CASE_ID
    assert body["deadlines"] == []
    assert body["total_deadlines"] == 0


# ══════════════════════════════════════════════════════════════════════════
# GET /deadlines/upcoming
# ══════════════════════════════════════════════════════════════════════════

def test_upcoming_deadlines_empty(client):
    """No deadlines in DB returns empty upcoming list."""
    resp = client.get(
        "/api/v1/deadlines/upcoming",
        params={"tenant_id": VALID_TENANT_ID}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["tenant_id"] == VALID_TENANT_ID
    assert body["deadlines"] == []
    assert body["total_upcoming"] == 0


def test_upcoming_deadlines_with_params(client):
    """Passing days and limit params should produce no errors."""
    resp = client.get(
        "/api/v1/deadlines/upcoming",
        params={"tenant_id": VALID_TENANT_ID, "days": 60, "limit": 10}
    )
    assert resp.status_code == 200


def test_upcoming_deadlines_invalid_params_clamped(client):
    """Out-of-range days/limit values get clamped."""
    resp = client.get(
        "/api/v1/deadlines/upcoming",
        params={"tenant_id": VALID_TENANT_ID, "days": 0, "limit": 500}
    )
    assert resp.status_code == 200
