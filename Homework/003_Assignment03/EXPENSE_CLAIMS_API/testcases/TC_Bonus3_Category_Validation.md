# Bonus 3: Expense Category Validation Test Cases

**Project:** Expense Claims API  
**Requirement:** Restrict `category` to `TRAVEL`, `MEALS`, `EQUIPMENT`, `TRAINING` using `Literal` in `models.py`.  
**Endpoints:** `POST /expenses`, `PUT /expenses/{expense_id}`, `GET /expenses/{expense_id}`  
**Documentation location:** `testcases/TC_Bonus3_Category_Validation.md`  
**Execution status:** Not yet recorded.

## Test Case Summary

| Test Type | Number |
|---|---:|
| Positive (+ve) | 5 |
| Negative (-ve) | 5 |
| **Total** | **10** |

## Test Case Inventory

| Test Case ID | Type | Scenario | Test Data | Expected HTTP Result | Additional Verification |
|---|---|---|---|---|---|
| TC_BONUS3_001 | Positive | POST with `TRAVEL` | Category `TRAVEL` | 201 Created | Expense saved with `TRAVEL` |
| TC_BONUS3_002 | Positive | POST with `MEALS` | Category `MEALS` | 201 Created | Expense saved with `MEALS` |
| TC_BONUS3_003 | Positive | POST with `EQUIPMENT` | Category `EQUIPMENT` | 201 Created | Expense saved with `EQUIPMENT` |
| TC_BONUS3_004 | Positive | POST with `TRAINING` | Category `TRAINING` | 201 Created | Expense saved with `TRAINING` |
| TC_BONUS3_005 | Negative | POST with unknown category | Category `FOOD` | 422 Unprocessable Entity | No record created |
| TC_BONUS3_006 | Negative | POST with lowercase category | Category `travel` | 422 Unprocessable Entity | Case-sensitive restriction enforced |
| TC_BONUS3_007 | Positive | PUT with valid category | Update existing ID to `EQUIPMENT` | 200 OK | Updated category returned |
| TC_BONUS3_008 | Negative | PUT with unknown category | Category `HOTEL` | 422 Unprocessable Entity | Update rejected |
| TC_BONUS3_009 | Negative | Verify rejected POST is not saved | GET invalid-POST ID | 404 Not Found | Original database unchanged |
| TC_BONUS3_010 | Negative | Verify rejected PUT does not alter record | GET same ID after invalid PUT | 200 OK | Original category and other fields unchanged |

> **Test count clarification:** TC_BONUS3_009 and TC_BONUS3_010 are negative-path verification checks. Their GET responses are 404 and 200 respectively; they verify rejection of earlier invalid write attempts.

## Sample Test Data

For a safe, repeatable manual or automated run, use test-only IDs that do not exist in `expenses`. The following IDs are examples and must be checked for availability first.

### Valid POST payload template (TC_BONUS3_001 to TC_BONUS3_004)

```json
{
  "id": 201,
  "employee": "Bonus Test User",
  "category": "TRAVEL",
  "amount": 2500,
  "status": "PENDING"
}
```

Use distinct IDs for the other positive POST cases, for example 202/MEALS, 203/EQUIPMENT, 204/TRAINING.

### Invalid POST payload (TC_BONUS3_005)

```json
{
  "id": 205,
  "employee": "Bonus Test User",
  "category": "FOOD",
  "amount": 2500,
  "status": "PENDING"
}
```

For TC_BONUS3_006, use ID 206 and `"category": "travel"`.

### Valid PUT payload (TC_BONUS3_007)

Use an existing test-only record, for example ID 201:

```json
{
  "employee": "Updated Bonus User",
  "category": "EQUIPMENT",
  "amount": 6000,
  "status": "PENDING"
}
```

### Invalid PUT payload (TC_BONUS3_008)

```json
{
  "employee": "Updated Bonus User",
  "category": "HOTEL",
  "amount": 3500,
  "status": "PENDING"
}
```

Apply it to the same test-only record and use GET afterward to verify no modification (TC_BONUS3_010). TC_BONUS3_009 checks that ID 205 is absent after its rejected POST.

## Preconditions

1. `Expense` and `ExpenseUpdate` in `models.py` both use the same allowed category `Literal`.
2. `main.py` uses these Pydantic models for POST and PUT requests.
3. FastAPI is running for manual Swagger checks at `http://127.0.0.1:8000/docs`.
4. Existing homework expense records (the original 13) must not be modified during these tests.
5. For automation, use an isolated mock repository or separate test database; the IDs above are intended for test data only.

## Manual Execution Steps

1. Open Swagger UI at `http://127.0.0.1:8000/docs`.
2. Choose the POST or PUT endpoint, click **Try it out**, enter the corresponding body, and click **Execute**.
3. Compare response status and body with the inventory above.
4. For TC_BONUS3_009 and TC_BONUS3_010, call GET after the rejected write to verify persistence did not change.
5. Remove successfully inserted test records (IDs 201 through 204) after the tests, but only if they are the records you created for testing.
6. Confirm the original 13 rows remain intact.

## Automation Traceability

**Suggested automation file:** `tests/test_bonus3.py`  
**Suggested execution command once implemented:**

```powershell
python -m pytest tests/test_bonus3.py -v
```

This Markdown defines the planned tests; it does **not** mean that an automation script has already been implemented.

## Execution Record

| Test Case ID | Actual Status | Actual Code | Remarks / Defect |
|---|---|---|---|
| TC_BONUS3_001 | Not run | | |
| TC_BONUS3_002 | Not run | | |
| TC_BONUS3_003 | Not run | | |
| TC_BONUS3_004 | Not run | | |
| TC_BONUS3_005 | Not run | | |
| TC_BONUS3_006 | Not run | | |
| TC_BONUS3_007 | Not run | | |
| TC_BONUS3_008 | Not run | | |
| TC_BONUS3_009 | Not run | | |
| TC_BONUS3_010 | Not run | | |

**Result summary:** Passed: ___ / Failed: ___ / Blocked: ___ / Not run: ___
