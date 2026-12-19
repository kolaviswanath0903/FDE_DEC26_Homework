# Bonus 2: PUT Update Expense - Automated Test Cases

**Assignment:** Expense Claims API  
**Endpoint:** `PUT /expenses/{expense_id}`  
**Automation:** `tests/test_bonus2.py` using pytest and FastAPI TestClient  
**Data strategy:** Isolated in-memory fixture; does not modify PostgreSQL.

## Summary

| Test category | Count |
|---|---:|
| Positive (+ve) | 2 |
| Negative (-ve) | 4 |
| **Total** | **6** |

## Test cases

| ID | Type | Scenario | Input | Expected result |
|---|---|---|---|---|
| TC_BONUS2_001 | Negative | Update nonexistent ID | PUT `/expenses/999` with valid body | 404, `Expense not found` |
| TC_BONUS2_002 | Negative | Negative amount | PUT `/expenses/100`, amount `-500` | 422, existing amount unchanged |
| TC_BONUS2_003 | Negative | Non-numeric amount | PUT `/expenses/100`, amount `"abc"` | 422 |
| TC_BONUS2_004 | Negative | Missing required category | PUT `/expenses/100` without `category` | 422 |
| TC_BONUS2_005 | Positive | Update all editable fields | PUT `/expenses/100` using valid payload | 200, updated fields, unchanged ID, `MANAGER_REVIEW` |
| TC_BONUS2_006 | Positive | Confirm update persisted in fixture | PUT and then GET `/expenses/100` | GET 200 with updated values/approval |

## Fixture starting state

```json
{"id": 100, "employee": "Original User", "category": "TRAVEL", "amount": 2000.0, "status": "PENDING"}
```

## Valid PUT payload

```json
{"employee": "Updated User", "category": "EQUIPMENT", "amount": 6000, "status": "PENDING"}
```

## Preconditions

- Bonus 2 `ExpenseUpdate` is present in `models.py`.
- Bonus 2 `update_expense()` is imported into `main.py` and the PUT endpoint is registered.
- Install `pytest`, `fastapi`, and `httpx` in your project's virtual environment.
- The fixture replaces `main.update_expense` and `main.get_expense` per test, preserving real data.

## Run

From the `EXPENSE_CLAIMS_API` root directory:

```powershell
python -m pytest tests/test_bonus2.py -v
```

To collect IDs only:

```powershell
python -m pytest tests/test_bonus2.py --collect-only -q
```

## Execution record

| Test case ID | Actual result | Remark |
|---|---|---|
| TC_BONUS2_001 | Not run | |
| TC_BONUS2_002 | Not run | |
| TC_BONUS2_003 | Not run | |
| TC_BONUS2_004 | Not run | |
| TC_BONUS2_005 | Not run | |
| TC_BONUS2_006 | Not run | |

**Expected if everything is implemented correctly:** 6 passed. Update after actually running. These tests verify the HTTP endpoint and business-rule integration using mocked persistence; they are not PostgreSQL integration tests.
