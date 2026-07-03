"""End-to-end tests exercising the API through FastAPI's TestClient."""

import pytest
from fastapi.testclient import TestClient

from app import database
from app.auth import DEFAULT_API_KEY
from app.main import app

client = TestClient(app)
AUTH = {"X-API-Key": DEFAULT_API_KEY}


@pytest.fixture(autouse=True)
def _reset_store():
    """Re-seed the in-memory store before every test for isolation."""
    database._seed()
    yield
    database._seed()


def test_root_is_public():
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.json()
    assert body["service"] == "agy-sample-app"
    assert body["plans"] >= 1


def test_list_plans_requires_api_key():
    assert client.get("/plans").status_code == 401
    resp = client.get("/plans", headers=AUTH)
    assert resp.status_code == 200
    codes = {p["code"] for p in resp.json()}
    assert "basic" in codes and "pro" in codes


def test_create_subscription_creates_invoice():
    resp = client.post(
        "/subscriptions",
        json={"user_id": 2, "plan_code": "pro"},
        headers=AUTH,
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["subscription"]["plan_id"] is not None
    assert body["invoice"]["amount_cents"] == 2900
    assert body["invoice"]["status"] == "paid"


def test_create_subscription_rejects_unknown_plan():
    resp = client.post(
        "/subscriptions",
        json={"user_id": 1, "plan_code": "does_not_exist"},
        headers=AUTH,
    )
    assert resp.status_code == 404


def test_create_subscription_rejects_unknown_user():
    resp = client.post(
        "/subscriptions",
        json={"user_id": 999, "plan_code": "basic"},
        headers=AUTH,
    )
    assert resp.status_code == 404


def test_change_plan_returns_adjustment():
    resp = client.post(
        "/subscriptions/1/change-plan",
        json={"new_plan_code": "pro"},
        headers=AUTH,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["subscription"]["plan_id"] == database.get_plan_by_code("pro").id
    assert "adjustment" in body


def test_list_invoices_has_formatted_line():
    resp = client.get("/invoices", headers=AUTH)
    assert resp.status_code == 200
    rows = resp.json()
    assert rows
    assert rows[0]["line"].startswith("Invoice #")
