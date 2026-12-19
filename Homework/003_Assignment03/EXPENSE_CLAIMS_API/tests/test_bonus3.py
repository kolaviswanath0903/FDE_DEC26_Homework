"""Bonus 3 category validation tests (TC_BONUS3_001 to TC_BONUS3_010).

Run from EXPENSE_CLAIMS_API root:
    python -m pytest tests/test_bonus3.py -v

All repository actions are mocked. Your real PostgreSQL database is untouched.
"""

from copy import deepcopy

import pytest
from fastapi.testclient import TestClient
from psycopg.errors import UniqueViolation

import main


@pytest.fixture
def client(monkeypatch):
    # Fresh in-memory database for EVERY individual test.
    records = {
        100: {
            "id": 100,
            "employee": "Original User",
            "category": "TRAVEL",
            "amount": 2000.0,
            "status": "PENDING",
        }
    }

    def fake_get(expense_id):
        record = records.get(expense_id)
        return deepcopy(record) if record is not None else None

    def fake_add(expense):
        if expense["id"] in records:
            raise UniqueViolation("Duplicate ID")
        records[expense["id"]] = deepcopy(expense)
        return deepcopy(records[expense["id"]])

    def fake_update(expense_id, expense):
        if expense_id not in records:
            return None
        records[expense_id].update(deepcopy(expense))
        return deepcopy(records[expense_id])

    monkeypatch.setattr(main, "get_expense", fake_get)
    monkeypatch.setattr(main, "add_expense", fake_add)
    monkeypatch.setattr(main, "update_expense", fake_update)

    with TestClient(main.app) as test_client:
        yield test_client


def post_data(expense_id, category):
    return {
        "id": expense_id,
        "employee": "Bonus Test User",
        "category": category,
        "amount": 2500,
        "status": "PENDING",
    }


def put_data(category):
    return {
        "employee": "Updated Bonus User",
        "category": category,
        "amount": 6000,
        "status": "PENDING",
    }


# Four valid categories, with one clearly labeled test per documented ID.
def test_TC_BONUS3_001_post_travel(client):
    response = client.post("/expenses", json=post_data(201, "TRAVEL"))
    assert response.status_code == 201
    assert response.json()["category"] == "TRAVEL"
    assert client.get("/expenses/201").json()["category"] == "TRAVEL"


def test_TC_BONUS3_002_post_meals(client):
    response = client.post("/expenses", json=post_data(202, "MEALS"))
    assert response.status_code == 201
    assert response.json()["category"] == "MEALS"
    assert client.get("/expenses/202").json()["category"] == "MEALS"


def test_TC_BONUS3_003_post_equipment(client):
    response = client.post("/expenses", json=post_data(203, "EQUIPMENT"))
    assert response.status_code == 201
    assert response.json()["category"] == "EQUIPMENT"
    assert client.get("/expenses/203").json()["category"] == "EQUIPMENT"


def test_TC_BONUS3_004_post_training(client):
    response = client.post("/expenses", json=post_data(204, "TRAINING"))
    assert response.status_code == 201
    assert response.json()["category"] == "TRAINING"
    assert client.get("/expenses/204").json()["category"] == "TRAINING"


def test_TC_BONUS3_005_post_invalid_food(client):
    response = client.post("/expenses", json=post_data(205, "FOOD"))
    assert response.status_code == 422
    assert any("category" in str(error.get("loc")) for error in response.json()["detail"])


def test_TC_BONUS3_006_post_lowercase_travel(client):
    response = client.post("/expenses", json=post_data(206, "travel"))
    assert response.status_code == 422


def test_TC_BONUS3_007_put_valid_category(client):
    response = client.put("/expenses/100", json=put_data("EQUIPMENT"))
    assert response.status_code == 200
    assert response.json()["id"] == 100
    assert response.json()["category"] == "EQUIPMENT"
    assert response.json()["approval"] == "MANAGER_REVIEW"


def test_TC_BONUS3_008_put_invalid_hotel(client):
    response = client.put("/expenses/100", json=put_data("HOTEL"))
    assert response.status_code == 422


def test_TC_BONUS3_009_rejected_post_not_saved(client):
    rejected = client.post("/expenses", json=post_data(205, "FOOD"))
    assert rejected.status_code == 422
    lookup = client.get("/expenses/205")
    assert lookup.status_code == 404


def test_TC_BONUS3_010_rejected_put_leaves_record_unchanged(client):
    before = client.get("/expenses/100")
    assert before.status_code == 200
    rejected = client.put("/expenses/100", json=put_data("HOTEL"))
    assert rejected.status_code == 422
    after = client.get("/expenses/100")
    assert after.status_code == 200
    assert after.json() == before.json()
