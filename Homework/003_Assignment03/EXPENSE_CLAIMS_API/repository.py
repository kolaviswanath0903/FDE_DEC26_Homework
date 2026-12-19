# PART D: POSTGRESQL REPOSITORY OPERATIONS

from database import get_connection


# Function 1: Retrieve all expenses
def get_all_expenses():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT id, employee, category, amount, status
                FROM expenses
                ORDER BY id
            """)

            records = cursor.fetchall()

            return records


# Function 2: Retrieve an expense by ID
def get_expense(expense_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT id, employee, category, amount, status
                FROM expenses
                WHERE id = %s
            """, (expense_id,))

            record = cursor.fetchone()

            return record


# Function 3: Insert a new expense
def add_expense(expense):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO expenses
                    (id, employee, category, amount, status)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, employee, category, amount, status
            """, (
                expense["id"],
                expense["employee"],
                expense["category"],
                expense["amount"],
                expense.get("status", "PENDING")
            ))

            return cursor.fetchone()


# Function 4: Delete an expense by ID
def delete_expense(expense_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM expenses
                WHERE id = %s
                RETURNING id
            """, (expense_id,))

            deleted_record = cursor.fetchone()

            return deleted_record is not None

# --------------------------------------------------
# BONUS 2: UPDATE EXISTING EXPENSE
# --------------------------------------------------

def update_expense(expense_id, expense):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                UPDATE expenses

                SET employee = %s,
                    category = %s,
                    amount = %s,
                    status = %s

                WHERE id = %s

                RETURNING
                    id,
                    employee,
                    category,
                    amount,
                    status
                """,
                (
                    expense["employee"],
                    expense["category"],
                    expense["amount"],
                    expense["status"],
                    expense_id
                )
            )

            updated_record = cursor.fetchone()

            return updated_record