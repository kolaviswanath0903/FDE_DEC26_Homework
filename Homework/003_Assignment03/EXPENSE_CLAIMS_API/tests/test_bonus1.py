import pytest
from copy import deepcopy

from fastapi.testclient import TestClient
from psycopg.errors import UniqueViolation

import main


# ------------------------------------------
# Test data and isolated repository
# ------------------------------------------

@pytest.fixture
def client(monkeypatch):

    records = {
        5: {
            "id": 5,
            "employee": "Elena Ruiz",
            "category": "TRAVEL",
            "amount": 52000.0,
            "status": "PENDING"
        }
    }

    def get_all():
        return deepcopy(list(records.values()))

    def get_one(expense_id):
        return deepcopy(records.get(expense_id))

    def add_one(expense):

        if expense["id"] in records:
            raise UniqueViolation("Duplicate expense ID")

        records[expense["id"]] = deepcopy(expense)

        return deepcopy(expense)

    def delete_one(expense_id):

        if expense_id not in records:
            return False

        del records[expense_id]
        return True

    # Replace repository calls only during tests
    monkeypatch.setattr(main, "get_all_expenses", get_all)
    monkeypatch.setattr(main, "get_expense", get_one)
    monkeypatch.setattr(main, "add_expense", add_one)
    monkeypatch.setattr(main, "delete_expense", delete_one)

    with TestClient(main.app) as test_client:
        yield test_client


# ------------------------------------------
# TC_API_001: GET all expenses
# ------------------------------------------

def test_TC_API_001_get_all(client):

    response = client.get("/expenses")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ------------------------------------------
# TC_API_002: GET existing expense
# ------------------------------------------

def test_TC_API_002_get_existing(client):

    response = client.get("/expenses/5")

    assert response.status_code == 200
    assert response.json()["id"] == 5
    assert response.json()["approval"] == "FINANCE_REVIEW"


# ------------------------------------------
# TC_API_003: GET nonexistent expense
# ------------------------------------------

def test_TC_API_003_get_missing(client):

    response = client.get("/expenses/999")

    assert response.status_code == 404


# ------------------------------------------
# TC_API_004: POST valid expense
# ------------------------------------------

def test_TC_API_004_post_valid(client):

    expense = {
        "id": 20,
        "employee": "Test User",
        "category": "TRAVEL",
        "amount": 60000
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 201
    assert response.json()["approval"] == "FINANCE_REVIEW"

    # Verify the record can be retrieved
    result = client.get("/expenses/20")

    assert result.status_code == 200
    assert result.json()["id"] == 20


# ------------------------------------------
# TC_API_005: POST duplicate ID
# ------------------------------------------

def test_TC_API_005_duplicate_id(client):

    expense = {
        "id": 5,
        "employee": "Duplicate User",
        "category": "TRAVEL",
        "amount": 1000
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 400


# ------------------------------------------
# TC_API_006: POST negative amount
# ------------------------------------------

def test_TC_API_006_negative_amount(client):

    expense = {
        "id": 21,
        "employee": "Test User",
        "category": "MEALS",
        "amount": -500
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 422


# ------------------------------------------
# TC_API_007: DELETE existing expense
# ------------------------------------------

def test_TC_API_007_delete_existing(client):

    expense = {
        "id": 20,
        "employee": "Test User",
        "category": "TRAVEL",
        "amount": 1500
    }

    client.post("/expenses", json=expense)

    response = client.delete("/expenses/20")

    assert response.status_code == 200

    # Verify record was deleted
    result = client.get("/expenses/20")

    assert result.status_code == 404


# ------------------------------------------
# TC_API_008: DELETE nonexistent expense
# ------------------------------------------

def test_TC_API_008_delete_missing(client):

    response = client.delete("/expenses/999")

    assert response.status_code == 404


# ------------------------------------------
# TC_API_009: GET summary
# ------------------------------------------

def test_TC_API_009_summary(client):

    response = client.get("/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_claims"] == 1
    assert data["total_amount"] == 52000.0
    assert data["by_approval"]["FINANCE_REVIEW"] == 1