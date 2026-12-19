import csv
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "data" / "expenses.csv"
JSON_FILE = BASE_DIR / "data" / "expenses.json"


def load_csv():

    expenses = []
    loaded_ids = set()
    skipped_ids = []

    with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            try:
                expense_id = int(row["id"])
                amount = float(row["amount"])

            except (ValueError, TypeError):
                skipped_ids.append(row["id"])
                continue

            # Skip zero or negative amounts
            if amount <= 0:
                skipped_ids.append(expense_id)
                continue

            # Skip duplicate IDs
            if expense_id in loaded_ids:
                skipped_ids.append(expense_id)
                continue

            # Keep the first valid occurrence of each ID
            loaded_ids.add(expense_id)

            # Empty employee becomes None
            employee = row["employee"].strip()

            if employee == "":
                employee = None

            expense = {
                "id": expense_id,
                "employee": employee,
                "category": row["category"].strip(),
                "amount": amount,
                "status": "PENDING"
            }

            expenses.append(expense)

    with open(JSON_FILE, "w", encoding="utf-8") as file:

        json.dump(expenses, file, indent=2)

    print(
        f"Loaded {len(expenses)}, "
        f"skipped {len(skipped_ids)} "
        f"(ids {', '.join(map(str, skipped_ids))})"
    )


if __name__ == "__main__":
    load_csv()