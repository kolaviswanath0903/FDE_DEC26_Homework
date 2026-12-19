# PART E: EXPENSE CLAIMS FASTAPI APPLICATION

from fastapi import FastAPI, HTTPException
from psycopg.errors import UniqueViolation
from typing import Literal

from models import Expense, ExpenseUpdate

from repository import (
    get_all_expenses,
    get_expense,
    add_expense,
    delete_expense,
    update_expense
)

from service import (
    with_approval,
    summarize
)


# Create FastAPI application
app = FastAPI(
    title="Expense Claims Management API",
    description="Week 2 Homework - Expense Claims API",
    version="1.0.0"
)


# Convert database records into regular dictionaries
def format_expense(record):

    if record is None:
        return None

    expense = dict(record)

    # PostgreSQL NUMERIC values may be Decimal
    expense["amount"] = float(expense["amount"])

    return expense


# --------------------------------------------------
# API 1 / BONUS 1: GET ALL EXPENSES, optionally filtered by approval
# --------------------------------------------------

@app.get("/expenses")
def read_all_expenses(
    approval: Literal[
        "AUTO_APPROVE",
        "MANAGER_REVIEW",
        "FINANCE_REVIEW",
        "INVALID"
    ] | None = None
):
    records = get_all_expenses()

    expenses = []

    for record in records:

        expense = format_expense(record)

        result = with_approval(expense)

        if approval is not None and result["approval"] != approval:
            continue

        expenses.append(result)

    return expenses


# --------------------------------------------------
# API 2: GET EXPENSE BY ID
# --------------------------------------------------

@app.get("/expenses/{expense_id}")
def read_expense(expense_id: int):

    record = get_expense(expense_id)

    if record is None:

        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    expense = format_expense(record)

    return with_approval(expense)


# --------------------------------------------------
# API 3: ADD NEW EXPENSE
# --------------------------------------------------

@app.post("/expenses", status_code=201)
def create_expense(expense: Expense):

    expense_data = expense.model_dump()

    try:

        new_record = add_expense(expense_data)

    except UniqueViolation:

        raise HTTPException(
            status_code=400,
            detail="Expense ID already exists"
        )

    result = format_expense(new_record)

    return with_approval(result)


# --------------------------------------------------
# API 4: DELETE EXPENSE
# --------------------------------------------------

@app.delete("/expenses/{expense_id}")
def remove_expense(expense_id: int):

    deleted = delete_expense(expense_id)

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return {
        "message": "Expense deleted successfully",
        "deleted_id": expense_id
    }

# --------------------------------------------------
# BONUS 2: UPDATE EXPENSE
# --------------------------------------------------

@app.put("/expenses/{expense_id}")
def update_existing_expense(
    expense_id: int,
    expense: ExpenseUpdate
):

    # Convert Pydantic model to dictionary
    expense_data = expense.model_dump()

    # Update expense in PostgreSQL
    updated_record = update_expense(
        expense_id,
        expense_data
    )

    # Handle nonexistent expense
    if updated_record is None:

        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    # Convert PostgreSQL record to dictionary
    result = format_expense(updated_record)

    # Calculate approval using existing business rules
    return with_approval(result)


# --------------------------------------------------
# API 5: EXPENSE SUMMARY
# --------------------------------------------------

@app.get("/summary")
def expense_summary():

    records = get_all_expenses()

    expenses = []

    for record in records:

        expense = format_expense(record)

        expenses.append(expense)

    return summarize(expenses)

