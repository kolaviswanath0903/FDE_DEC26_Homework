# PART B + BONUS 2 + BONUS 3
# EXPENSE VALIDATION MODELS

from typing import Literal

from pydantic import BaseModel, Field


# Allowed expense categories
ExpenseCategory = Literal[
    "TRAVEL",
    "MEALS",
    "EQUIPMENT",
    "TRAINING"
]


# --------------------------------------
# Model 1: Create Expense (POST)
# --------------------------------------

class Expense(BaseModel):

    id: int

    employee: str | None = None

    category: ExpenseCategory

    amount: float = Field(gt=0)

    status: str = "PENDING"


# --------------------------------------
# Model 2: Update Expense (PUT)
# --------------------------------------

class ExpenseUpdate(BaseModel):

    employee: str | None

    category: ExpenseCategory

    amount: float = Field(gt=0)

    status: str