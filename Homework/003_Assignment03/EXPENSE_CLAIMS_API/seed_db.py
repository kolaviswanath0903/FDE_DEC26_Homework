# PART D: INSERT JSON EXPENSE RECORDS INTO POSTGRESQL

import json
from pathlib import Path

from database import get_connection


# Step 1: Locate expenses.json
BASE_DIR = Path(__file__).resolve().parent

JSON_FILE = BASE_DIR / "data" / "expenses.json"


# Step 2: Read expense records
def load_expenses():

    with open(JSON_FILE, "r", encoding="utf-8") as file:

        expenses = json.load(file)

    return expenses


# Step 3: Insert records into PostgreSQL
def seed_database():

    expenses = load_expenses()

    inserted_count = 0
    skipped_count = 0

    # Establish database connection
    with get_connection() as connection:

        with connection.cursor() as cursor:

            for expense in expenses:

                cursor.execute(
                    """
                    INSERT INTO expenses
                    (id, employee, category, amount, status)

                    VALUES (%s, %s, %s, %s, %s)

                    ON CONFLICT (id) DO NOTHING
                    """,
                    (
                        expense["id"],
                        expense["employee"],
                        expense["category"],
                        expense["amount"],
                        expense["status"]
                    )
                )

                # Check whether the record was inserted
                if cursor.rowcount == 1:
                    inserted_count += 1
                else:
                    skipped_count += 1

    # Step 4: Display results
    print("Database seeding completed")

    print("Total JSON records:", len(expenses))

    print("Inserted records:", inserted_count)

    print("Skipped existing records:", skipped_count)


# Step 5: Execute the function
if __name__ == "__main__":

    seed_database()