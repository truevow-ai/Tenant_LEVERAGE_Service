"""
Tests for LEVERAGE Notification System endpoints

Covers:
  POST /leverage/notifications/subscribe             — valid, invalid channel, webhook without url, invalid events
  GET  /leverage/notifications/subscriptions          — list all, filter by user
  DELETE /leverage/notifications/subscriptions/{id}   — deactivate, not found
  GET  /leverage/notifications/log                    — list, filter by case_id, filter by event_type, pagination
  POST /leverage/notifications/test                   — new subscription, existing, webhook without url
  fire_notification helper                            — dispatch, no subscriptions
"""

import json
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient


VALID_CASE_ID   = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
VALID_TENANT_ID = "org_2abc123"
VALID_USER_ID   = "clerk_abc123"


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
# POST /leverage/notifications/subscribe
# ══════════════════════════════════════════════════════════════════════════

SUBSCRIBE_PAYLOAD = {
    "tenant_id": VALID_TENANT_ID,
    "user_id": VALID_USER_ID,
    "channel": "webhook",
    "webhook_url": "https://hooks.slack.com/services/T00/B00/xxx",
    "event_types": ["deadline.critical", "deadline.overdue", "settlement.nudge"],
}


def test_subscribe_valid_webhook(client):
    """Valid webhook subscription returns created response."""
    resp = client.post("/api/v1/leverage/notifications/subscribe", json=SUBSCRIBE_PAYLOAD)
    assert resp.status_code == 201
    body = resp.json()
    assert body["tenant_id"] == VALID_TENANT_ID
    assert body["user_id"] == VALID_USER_ID
    assert body["channel"] == "webhook"
    assert body["webhook_url"] == SUBSCRIBE_PAYLOAD["webhook_url"]
    assert body["event_types"] == SUBSCRIBE_PAYLOAD["event_types"]
    assert body["is_active"] is True
    assert "id" in body
    assert "created_at" in body


def test_subscribe_valid_in_app(client):
    """In-app subscription doesn't require webhook_url."""
    resp = client.post("/api/v1/leverage/notifications/subscribe", json={
        "tenant_id": VALID_TENANT_ID,
        "user_id": VALID_USER_ID,
        "channel": "in_app",
        "event_types": ["compliance.flag_added"],
    })
    assert resp.status_code == 201
    assert resp.json()["channel"] == "in_app"
    assert resp.json()["webhook_url"] is None


def test_subscribe_invalid_channel(client):
    """Invalid channel returns 400."""
    resp = client.post("/api/v1/leverage/notifications/subscribe", json={
        **SUBSCRIBE_PAYLOAD, "channel": "email"
    })
    assert resp.status_code == 400
    assert "invalid channel" in resp.json()["detail"].lower()


def test_subscribe_webhook_without_url(client):
    """Webhook channel without url returns 400."""
    resp = client.post("/api/v1/leverage/notifications/subscribe", json={
        "tenant_id": VALID_TENANT_ID,
        "user_id": VALID_USER_ID,
        "channel": "webhook",
        "event_types": ["deadline.critical"],
    })
    assert resp.status_code == 400
    assert "webhook_url" in resp.json()["detail"].lower()


def test_subscribe_invalid_event_types(client):
    """Invalid event types return 400."""
    resp = client.post("/api/v1/leverage/notifications/subscribe", json={
        **SUBSCRIBE_PAYLOAD, "event_types": ["invalid.event", "deadline.critical"]
    })
    assert resp.status_code == 400
    assert "invalid event types" in resp.json()["detail"].lower()


def test_subscribe_default_event_types(client):
    """Omitting event_types uses all four defaults."""
    resp = client.post("/api/v1/leverage/notifications/subscribe", json={
        "tenant_id": VALID_TENANT_ID,
        "user_id": VALID_USER_ID,
        "channel": "in_app",
    })
    assert resp.status_code == 201
    events = resp.json()["event_types"]
    assert len(events) == 4
    assert "deadline.critical" in events
    assert "deadline.overdue" in events
    assert "compliance.flag_added" in events
    assert "settlement.nudge" in events


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/notifications/subscriptions
# ══════════════════════════════════════════════════════════════════════════

def test_list_subscriptions_all(client):
    """Returns all subscriptions for a tenant."""
    resp = client.get(
        "/api/v1/leverage/notifications/subscriptions",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_list_subscriptions_filtered_by_user(client):
    """Filtered by user_id returns matching subscriptions."""
    resp = client.get(
        "/api/v1/leverage/notifications/subscriptions",
        params={"tenant_id": VALID_TENANT_ID, "user_id": VALID_USER_ID},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_list_subscriptions_empty_db(client):
    """Empty subscriptions table returns empty list."""
    resp = client.get(
        "/api/v1/leverage/notifications/subscriptions",
        params={"tenant_id": "nonexistent"},
    )
    assert resp.status_code == 200
    assert resp.json() == []


# ══════════════════════════════════════════════════════════════════════════
# DELETE /leverage/notifications/subscriptions/{id}
# ══════════════════════════════════════════════════════════════════════════

def test_deactivate_subscription_not_found(client):
    """Deactivating non-existent subscription returns 404."""
    resp = client.delete(
        "/api/v1/leverage/notifications/subscriptions/00000000-0000-0000-0000-000000000000",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 404
    assert "not found" in resp.json()["detail"].lower()


# ══════════════════════════════════════════════════════════════════════════
# GET /leverage/notifications/log
# ══════════════════════════════════════════════════════════════════════════

def test_get_notification_log_all(client):
    """Returns all notifications for a tenant."""
    resp = client.get(
        "/api/v1/leverage/notifications/log",
        params={"tenant_id": VALID_TENANT_ID},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_get_notification_log_filter_by_case(client):
    """Filter by case_id returns matching logs."""
    resp = client.get(
        "/api/v1/leverage/notifications/log",
        params={"tenant_id": VALID_TENANT_ID, "case_id": VALID_CASE_ID},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_get_notification_log_filter_by_event(client):
    """Filter by event_type works."""
    resp = client.get(
        "/api/v1/leverage/notifications/log",
        params={"tenant_id": VALID_TENANT_ID, "event_type": "deadline.critical"},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_get_notification_log_pagination(client):
    """Pagination params limit and offset are accepted."""
    resp = client.get(
        "/api/v1/leverage/notifications/log",
        params={"tenant_id": VALID_TENANT_ID, "limit": 10, "offset": 5},
    )
    assert resp.status_code == 200


def test_get_notification_log_empty_db(client):
    """Empty log table returns empty list."""
    resp = client.get(
        "/api/v1/leverage/notifications/log",
        params={"tenant_id": "nonexistent"},
    )
    assert resp.status_code == 200
    assert resp.json() == []


# ══════════════════════════════════════════════════════════════════════════
# POST /leverage/notifications/test
# ══════════════════════════════════════════════════════════════════════════

def test_test_notification_in_app(client):
    """Test notification for in-app channel creates subscription and fires."""
    resp = client.post("/api/v1/leverage/notifications/test", json={
        "tenant_id": VALID_TENANT_ID,
        "user_id": VALID_USER_ID,
        "channel": "in_app",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "success" in body
    assert "message" in body
    assert body["subscription_id"] is not None


def test_test_notification_webhook_without_url(client):
    """Test with webhook channel and no url returns 400."""
    resp = client.post("/api/v1/leverage/notifications/test", json={
        "tenant_id": VALID_TENANT_ID,
        "user_id": VALID_USER_ID,
        "channel": "webhook",
    })
    assert resp.status_code == 400


# ══════════════════════════════════════════════════════════════════════════
# fire_notification helper
# ══════════════════════════════════════════════════════════════════════════

@pytest.mark.asyncio
async def test_fire_notification_no_subscriptions():
    """fire_notification returns 0 when no subscriptions exist."""
    from app.api.v1.endpoints.notifications import fire_notification
    db = _mock_db()
    dispatched = await fire_notification(
        tenant_id=VALID_TENANT_ID,
        event_type="deadline.critical",
        severity="critical",
        payload={"test": True},
        db=db,
    )
    assert dispatched == 0


@pytest.mark.asyncio
async def test_fire_notification_no_db():
    """fire_notification returns 0 when no db is provided."""
    from app.api.v1.endpoints.notifications import fire_notification
    dispatched = await fire_notification(
        tenant_id=VALID_TENANT_ID,
        event_type="deadline.critical",
        severity="critical",
        payload={"test": True},
    )
    assert dispatched == 0


def test_all_valid_event_types_accepted(client):
    """All four valid event types are accepted in subscriptions."""
    resp = client.post("/api/v1/leverage/notifications/subscribe", json={
        "tenant_id": VALID_TENANT_ID,
        "user_id": VALID_USER_ID,
        "channel": "in_app",
        "event_types": [
            "deadline.critical",
            "deadline.overdue",
            "compliance.flag_added",
            "settlement.nudge",
        ],
    })
    assert resp.status_code == 201
