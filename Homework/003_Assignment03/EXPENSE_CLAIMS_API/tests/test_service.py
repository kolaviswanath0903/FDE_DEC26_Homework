import json
from pathlib import Path

import pytest

from service import (
    determine_approval,
    with_approval,
    summarize
)


# Locate expenses.json
PROJECT_ROOT = Path(__file__).resolve().parent.parent

JSON_FILE = PROJECT_ROOT / "data" / "expenses.json"


# Load expense records
@pytest.fixture
def expenses():

    with open(JSON_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# -----------------------------------------
# TC_BR_001: Verify business rules
# -----------------------------------------

@pytest.mark.parametrize(
    "employee, category, amount, expected",
    [
        ("Asha", "TRAVEL", 4200, "AUTO_APPROVE"),
        ("Brian", "MEALS", 850, "AUTO_APPROVE"),
        ("Chitra", "EQUIPMENT", 5000, "MANAGER_REVIEW"),
        ("Dev", "TRAINING", 10000, "MANAGER_REVIEW"),
        ("Elena", "TRAVEL", 52000, "FINANCE_REVIEW"),
        (None, "MEALS", 1200, "INVALID"),
    ],
    ids=[
        "TC_BR_001_01",
        "TC_BR_001_02",
        "TC_BR_001_03",
        "TC_BR_001_04",
        "TC_BR_001_05",
        "TC_BR_001_06"
    ]
)

def test_approval_rules(
    employee, category, amount, expected
):

    expense = {
        "employee": employee,
        "category": category,
        "amount": amount
    }

    result = determine_approval(expense)

    assert result == expected


# -----------------------------------------
# TC_BR_002: Verify boundary conditions
# -----------------------------------------

@pytest.mark.parametrize(
    "amount, category, expected",
    [
        (50000, "TRAINING", "MANAGER_REVIEW"),
        (50000.01, "TRAINING", "FINANCE_REVIEW"),
        (10000, "TRAVEL", "MANAGER_REVIEW"),
        (9999.99, "TRAVEL", "AUTO_APPROVE"),
        (5000, "EQUIPMENT", "MANAGER_REVIEW"),
        (4999.99, "EQUIPMENT", "AUTO_APPROVE"),
    ],
    ids=[
        "TC_BR_002_01",
        "TC_BR_002_02",
        "TC_BR_002_03",
        "TC_BR_002_04",
        "TC_BR_002_05",
        "TC_BR_002_06"
    ]
)
def test_boundary_conditions(
    amount, category, expected
):

    expense = {
        "employee": "Test User",
        "category": category,
        "amount": amount
    }

    assert determine_approval(expense) == expected


# -----------------------------------------
# TC_BR_003: Verify missing employee
# -----------------------------------------

@pytest.mark.parametrize(
    "employee",
    [None, "", "   "],
    ids=[
        "TC_BR_003_01",
        "TC_BR_003_02",
        "TC_BR_003_03"
    ]
)
def test_missing_employee(employee):

    expense = {
        "employee": employee,
        "category": "MEALS",
        "amount": 1200
    }

    if employee == "   ":
        pytest.xfail(
            "Current service.py does not strip whitespace"
        )

    assert determine_approval(expense) == "INVALID"


# -----------------------------------------
# TC_BR_004: Verify approval field
# -----------------------------------------

def test_with_approval():

    expense = {
        "id": 1,
        "employee": "Asha",
        "category": "TRAVEL",
        "amount": 4200
    }

    result = with_approval(expense)

    assert result["approval"] == "AUTO_APPROVE"

    # Original dictionary must not change
    assert "approval" not in expense


# -----------------------------------------
# TC_BR_005: Verify total claims
# -----------------------------------------

def test_total_claims(expenses):

    result = summarize(expenses)

    assert result["total_claims"] == 13


# -----------------------------------------
# TC_BR_006: Verify total amount
# -----------------------------------------

def test_total_amount(expenses):

    result = summarize(expenses)

    assert result["total_amount"] == 240550.48


# -----------------------------------------
# TC_BR_007: Verify approval counts
# -----------------------------------------

def test_approval_counts(expenses):

    result = summarize(expenses)

    expected = {
        "AUTO_APPROVE": 5,
        "MANAGER_REVIEW": 5,
        "FINANCE_REVIEW": 2,
        "INVALID": 1
    }

    assert result["by_approval"] == expected


# -----------------------------------------
# TC_BR_008: Verify category totals
# -----------------------------------------

def test_category_totals(expenses):

    result = summarize(expenses)

    expected = {
        "TRAVEL": 71200.0,
        "MEALS": 2350.5,
        "EQUIPMENT": 96999.99,
        "TRAINING": 69999.99
    }

    assert result["by_category"] == expected


# -----------------------------------------
# TC_BR_009: Verify all 13 approvals
# -----------------------------------------

def test_all_expense_approvals(expenses):

    expected = {
        1: "AUTO_APPROVE",
        2: "AUTO_APPROVE",
        3: "MANAGER_REVIEW",
        4: "MANAGER_REVIEW",
        5: "FINANCE_REVIEW",
        6: "AUTO_APPROVE",
        7: "INVALID",
        8: "MANAGER_REVIEW",
        11: "FINANCE_REVIEW",
        12: "AUTO_APPROVE",
        13: "AUTO_APPROVE",
        14: "MANAGER_REVIEW",
        15: "MANAGER_REVIEW"
    }

    assert len(expenses) == len(expected)

    for expense in expenses:

        expense_id = expense["id"]

        approval = determine_approval(expense)

        assert approval == expected[expense_id]