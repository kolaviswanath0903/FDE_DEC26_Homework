# Expense Claims API - Automated API Test Cases

**Homework part:** Part F - API Testing  
**Application:** Expense Claims Management API  
**Automation framework:** pytest + FastAPI TestClient  
**Automation file:** `tests/test_api.py`  
**Test case document location:** `testcases/TC_API_TestCases.md`  
**Execution status:** Not recorded (update after running tests)

## Test summary

| Type | Test cases | Count |
|---|---|---:|
| Positive (+ve) | TC_API_001, 002, 004, 007, 009 | 5 |
| Negative (-ve) | TC_API_003, 005, 006, 008 | 4 |
| **Total** | **TC_API_001 to TC_API_009** | **9** |

## Test case details

| Test case ID | Type | Method | Endpoint | Scenario | Input/test data | Expected HTTP status | Expected validation | Automation function |
|---|---|---|---|---|---|---:|---|---|
| TC_API_001 | Positive | GET | `/expenses` | Retrieve expense list | No request body; test fixture contains ID 5 | 200 | Response is a JSON list | `test_TC_API_001_get_all` |
| TC_API_002 | Positive | GET | `/expenses/5` | Retrieve existing expense | Expense ID 5 | 200 | ID is 5; `approval` is `FINANCE_REVIEW` | `test_TC_API_002_get_existing` |
| TC_API_003 | Negative | GET | `/expenses/999` | Retrieve nonexistent expense | Expense ID 999 | 404 | Expense not found | `test_TC_API_003_get_missing` |
| TC_API_004 | Positive | POST | `/expenses` | Insert valid expense | ID 20, Test User, TRAVEL, 60000 | 201 | `approval=FINANCE_REVIEW`; subsequent GET for ID 20 returns 200 | `test_TC_API_004_post_valid` |
| TC_API_005 | Negative | POST | `/expenses` | Insert duplicate ID | ID 5, Duplicate User, TRAVEL, 1000 | 400 | Duplicate ID rejected | `test_TC_API_005_duplicate_id` |
| TC_API_006 | Negative | POST | `/expenses` | Insert negative amount | ID 21, Test User, MEALS, -500 | 422 | Pydantic rejects amount | `test_TC_API_006_negative_amount` |
| TC_API_007 | Positive | DELETE | `/expenses/20` | Delete an existing record | First POST ID 20 with amount 1500, then DELETE ID 20 | 200 | DELETE succeeds; subsequent GET returns 404 | `test_TC_API_007_delete_existing` |
| TC_API_008 | Negative | DELETE | `/expenses/999` | Delete nonexistent record | Expense ID 999 | 404 | Record not found | `test_TC_API_008_delete_missing` |
| TC_API_009 | Positive | GET | `/summary` | Verify summary | Isolated fixture containing only expense ID 5, amount 52000 | 200 | `total_claims=1`, `total_amount=52000.0`, `FINANCE_REVIEW=1` | `test_TC_API_009_summary` |

## Test-data setup

The supplied `tests/test_api.py` uses a pytest `client` fixture that replaces repository calls **in memory** for each test. Its starting data is:

```json
{
  "id": 5,
  "employee": "Elena Ruiz",
  "category": "TRAVEL",
  "amount": 52000.0,
  "status": "PENDING"
}
```

This is **mock test data** and is independent of the 13 real expenses in PostgreSQL. Thus, the summary test expects **1** claim, not 13. The test fixture is reset for each test. No real database inserts or deletes are required for these tests.

### POST payload for TC_API_004

```json
{
  "id": 20,
  "employee": "Test User",
  "category": "TRAVEL",
  "amount": 60000
}
```

### POST payload for TC_API_005

```json
{
  "id": 5,
  "employee": "Duplicate User",
  "category": "TRAVEL",
  "amount": 1000
}
```

### POST payload for TC_API_006

```json
{
  "id": 21,
  "employee": "Test User",
  "category": "MEALS",
  "amount": -500
}
```

### POST payload used before TC_API_007 deletion

```json
{
  "id": 20,
  "employee": "Test User",
  "category": "TRAVEL",
  "amount": 1500
}
```

## Preconditions

1. Run commands from the `EXPENSE_CLAIMS_API` project root with the virtual environment activated.
2. `main.py`, `models.py`, and `service.py` exist and import correctly.
3. `pytest`, `fastapi`, and `httpx` are installed.
4. `tests/test_api.py` has the nine tests and its isolated in-memory `client` fixture.
5. The real PostgreSQL server does **not** need to be running for this isolated fixture, provided importing `main.py` succeeds.

## Execution commands

```powershell
# Run all nine API tests with test IDs in output
python -m pytest tests/test_api.py -v

# List collected tests without executing
python -m pytest tests/test_api.py --collect-only -q

# Execute one test by ID
python -m pytest tests/test_api.py -v -k TC_API_006
```

## Test execution record

| Test case ID | Actual result (PASS/FAIL/SKIP) | Remarks / defect ID |
|---|---|---|
| TC_API_001 | Not run | |
| TC_API_002 | Not run | |
| TC_API_003 | Not run | |
| TC_API_004 | Not run | |
| TC_API_005 | Not run | |
| TC_API_006 | Not run | |
| TC_API_007 | Not run | |
| TC_API_008 | Not run | |
| TC_API_009 | Not run | |

**Expected if the implementation is correct:** 9 passed, 0 failed. This is a target, not an observed result.

## Traceability / notes

- Documentation: `testcases/TC_API_TestCases.md`
- Automated test code: `tests/test_api.py`
- Application endpoints: `main.py`
- For **real PostgreSQL-backed integration tests**, run a separate controlled test database and seed it with isolated data. The above tests intentionally validate the API layer with mocked repository operations.
- These nine cases cover the scenarios previously requested; they do not replace every manual Swagger checklist item from the assignment.
