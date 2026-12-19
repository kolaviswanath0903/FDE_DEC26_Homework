from repository import (
    get_all_expenses,
    get_expense,
    add_expense,
    delete_expense
)


def run_tests():

    test_expense = {
        "id": 1001,
        "employee": "Repository Test",
        "category": "TRAVEL",
        "amount": 1500.00,
        "status": "PENDING"
    }

    # Remove leftover test record, if any
  #  delete_expense(1001)

    # Test existing records
    records = get_all_expenses()
    print("Total records:", len(records))

    # Test insertion
    added = add_expense(test_expense)
    print("Inserted record:", added)

    # Test retrieval
    found = get_expense(1001)
    print("Retrieved record:", found)

    # Test deletion
  #  deleted = delete_expense(1001)
   # print("Deleted successfully:", deleted)

    # Verify deletion
  #  print("Record after deletion:", get_expense(1001))

    # Verify final record count
    print("Final total records:", len(get_all_expenses()))


if __name__ == "__main__":
    run_tests()