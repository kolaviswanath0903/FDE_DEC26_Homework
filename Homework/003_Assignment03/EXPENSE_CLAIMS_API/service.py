# PART C: EXPENSE APPROVAL BUSINESS RULES


# Function 1: Determine approval status
def determine_approval(expense: dict) -> str:
    
    employee = expense["employee"]
    category = expense["category"]
    amount = expense["amount"]

    if not employee:
        return "INVALID"

    elif amount > 50000:
        return "FINANCE_REVIEW"

    elif amount >= 10000:
        return "MANAGER_REVIEW"

    elif category == "EQUIPMENT" and amount >= 5000:
        return "MANAGER_REVIEW"

    else:
        return "AUTO_APPROVE"


# Function 2: Add approval status to expense
def with_approval(expense):

    result = expense.copy()

    result["approval"] = determine_approval(expense)

    return result


# Function 3: Generate expense summary
def summarize(expenses):

    total_claims = len(expenses)
    total_amount = 0

    by_approval = {
        "AUTO_APPROVE": 0,
        "MANAGER_REVIEW": 0,
        "FINANCE_REVIEW": 0,
        "INVALID": 0
    }

    by_category = {}

    for expense in expenses:

        amount = expense["amount"]
        category = expense["category"]

        # Calculate total expense amount
        total_amount += amount

        # Count expenses by approval status
        approval = determine_approval(expense)
        by_approval[approval] += 1

        # Calculate amount by category
        if category in by_category:
            by_category[category] += amount
        else:
            by_category[category] = amount

    # Round category totals to 2 decimal places
    for category in by_category:
        by_category[category] = round(by_category[category], 2)

    # Return summary
    return {
        "total_claims": total_claims,
        "total_amount": round(total_amount, 2),
        "by_approval": by_approval,
        "by_category": by_category
    }