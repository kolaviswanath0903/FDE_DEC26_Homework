"""Bonus 2 PUT endpoint tests. Run from the project root using pytest."""
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient
import main


@pytest.fixture
def client(monkeypatch):
    # Fresh records for EVERY test. Real PostgreSQL is never changed.
    records = {
        100: {
            "id": 100,
            "employee": "Original User",
            "category": "TRAVEL",
            "amount": 2000.0,
            "status": "PENDING",
        }
    }

    def fake_update(expense_id, expense):
        if expense_id not in records:
            return None
        records[expense_id].update(deepcopy(expense))
        return deepcopy(records[expense_id])

    def fake_get(expense_id):
        record = records.get(expense_id)
        return deepcopy(record) if record is not None else None

    monkeypatch.setattr(main, "update_expense", fake_update)
    monkeypatch.setattr(main, "get_expense", fake_get)

    with TestClient(main.app) as test_client:
        yield test_client


VALID_UPDATE = {
    "employee": "Updated User",
    "category": "EQUIPMENT",
    "amount": 6000,
    "status": "PENDING",
}


def test_TC_BONUS2_001_nonexistent_expense(client):
    response = client.put("/expenses/999", json=VALID_UPDATE)
    assert response.status_code == 404
    assert response.json()["detail"] == "Expense not found"


def test_TC_BONUS2_002_negative_amount(client):
    body = {**VALID_UPDATE, "amount": -500}
    response = client.put("/expenses/100", json=body)
    assert response.status_code == 422
    assert client.get("/expenses/100").json()["amount"] == 2000.0


def test_TC_BONUS2_003_invalid_amount_text(client):
    body = {**VALID_UPDATE, "amount": "abc"}
    response = client.put("/expenses/100", json=body)
    assert response.status_code == 422


def test_TC_BONUS2_004_missing_required_field(client):
    body = {key: value for key, value in VALID_UPDATE.items() if key != "category"}
    response = client.put("/expenses/100", json=body)
    assert response.status_code == 422


def test_TC_BONUS2_005_successful_update(client):
    response = client.put("/expenses/100", json=VALID_UPDATE)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 100
    assert data["employee"] == "Updated User"
    assert data["category"] == "EQUIPMENT"
    assert data["amount"] == 6000.0
    assert data["status"] == "PENDING"
    assert data["approval"] == "MANAGER_REVIEW"


def test_TC_BONUS2_006_updated_record_retrievable(client):
    update_response = client.put("/expenses/100", json=VALID_UPDATE)
    assert update_response.status_code == 200

    response = client.get("/expenses/100")
    assert response.status_code == 200
    data = response.json()
    assert data["employee"] == "Updated User"
    assert data["category"] == "EQUIPMENT"
    assert data["amount"] == 6000.0
    assert data["approval"] == "MANAGER_REVIEW"
