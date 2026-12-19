# Expense Claims API: Business Rule Test Cases

**Module:** Expense Approval and Summary (`service.py`)  
**Automation script:** `tests/test_service.py`  
**Source data:** `data/expenses.json` (13 accepted records)  
**Scope:** Pure business logic; no direct PostgreSQL or API calls.

## 1. Business rules (apply in this order)

| Rule ID | Condition | Expected approval |
|---|---|---|
| BR_001 | Employee missing or empty (`None` or `""`) | `INVALID` |
| BR_002 | Amount > 50000 | `FINANCE_REVIEW` |
| BR_003 | Amount >= 10000 | `MANAGER_REVIEW` |
| BR_004 | Category is `EQUIPMENT` and amount >= 5000 | `MANAGER_REVIEW` |
| BR_005 | Otherwise | `AUTO_APPROVE` |

**Priority:** The first matching rule wins. Do not reorder rules. A whitespace-only name (`"   "`) is an *additional robustness test*, not an explicit homework requirement.

## 2. Automation test case checklist

| Test case ID | Test objective | Test function | Test inputs / dataset | Expected result | Type |
|---|---|---|---|---|---|
| TC_BR_001 | Validate approval rules | `test_approval_rules` | Six individual example expenses (see §3) | Correct approval per input | Positive |
| TC_BR_002 | Validate threshold boundaries | `test_boundary_conditions` | Six threshold expenses (see §3) | Correct approval at each boundary | Positive |
| TC_BR_003 | Reject missing employee | `test_missing_employee` | `None`, `""`, `"   "` | `INVALID`; whitespace case is currently marked XFAIL | Negative |
| TC_BR_004 | Add approval without altering input | `test_with_approval` | ID 1, Asha, TRAVEL, 4200 | Copy includes `AUTO_APPROVE`; original has no `approval` | Positive |
| TC_BR_005 | Summary claim count | `test_total_claims` | Loaded JSON | `total_claims = 13` | Positive |
| TC_BR_006 | Summary total amount | `test_total_amount` | Loaded JSON | `total_amount = 240550.48` | Positive |
| TC_BR_007 | Summary approval counts | `test_approval_counts` | Loaded JSON | AUTO 5, MANAGER 5, FINANCE 2, INVALID 1 | Positive |
| TC_BR_008 | Summary category totals | `test_category_totals` | Loaded JSON | TRAVEL 71200.00, MEALS 2350.50, EQUIPMENT 96999.99, TRAINING 69999.99 | Positive |
| TC_BR_009 | Validate approvals for all accepted records | `test_all_expense_approvals` | All 13 IDs from JSON | Matches expected ID mapping (see §4) | Positive |

**Inventory:** 9 documented test-case groups. With the parametrization in the previously supplied test script, pytest collects **21 individual executions**: 6 + 6 + 3 + six additional single tests. Under the current code, expect **20 passes and 1 XFAIL**, assuming the JSON matches the homework. Results are not yet executed/verified here.

## 3. Data for parameterized tests

### TC_BR_001: Rule examples (6 executions)

| Employee | Category | Amount | Expected |
|---|---|---:|---|
| Asha | TRAVEL | 4200 | AUTO_APPROVE |
| Brian | MEALS | 850 | AUTO_APPROVE |
| Chitra | EQUIPMENT | 5000 | MANAGER_REVIEW |
| Dev | TRAINING | 10000 | MANAGER_REVIEW |
| Elena | TRAVEL | 52000 | FINANCE_REVIEW |
| None | MEALS | 1200 | INVALID |

### TC_BR_002: Boundary examples (6 executions)

| Employee | Category | Amount | Expected |
|---|---|---:|---|
| Test User | TRAINING | 50000 | MANAGER_REVIEW |
| Test User | TRAINING | 50000.01 | FINANCE_REVIEW |
| Test User | TRAVEL | 10000 | MANAGER_REVIEW |
| Test User | TRAVEL | 9999.99 | AUTO_APPROVE |
| Test User | EQUIPMENT | 5000 | MANAGER_REVIEW |
| Test User | EQUIPMENT | 4999.99 | AUTO_APPROVE |

### TC_BR_003: Employee examples (3 executions)

| Employee | Expected | Notes |
|---|---|---|
| `None` | INVALID | Required behavior |
| `""` | INVALID | Required behavior |
| `"   "` | INVALID | Additional robustness check; marked XFAIL unless `service.py` strips spaces |

## 4. TC_BR_009: Expected approval by expense ID

| ID | Expected approval |
|---:|---|
| 1 | AUTO_APPROVE |
| 2 | AUTO_APPROVE |
| 3 | MANAGER_REVIEW |
| 4 | MANAGER_REVIEW |
| 5 | FINANCE_REVIEW |
| 6 | AUTO_APPROVE |
| 7 | INVALID |
| 8 | MANAGER_REVIEW |
| 11 | FINANCE_REVIEW |
| 12 | AUTO_APPROVE |
| 13 | AUTO_APPROVE |
| 14 | MANAGER_REVIEW |
| 15 | MANAGER_REVIEW |

## 5. Execute in VS Code terminal

From the `EXPENSE_CLAIMS_API` project root:

`python -m pytest tests/test_service.py -v`

Collect tests without executing them:

`python -m pytest tests/test_service.py --collect-only -q`

Run all earlier database and business tests together:

`python -m pytest tests/test_database.py tests/test_database_credentials.py tests/test_service.py -v`

**Note:** These tests read `data/expenses.json`; they do not verify the PostgreSQL contents. Keep the Markdown documentation in `test_cases/` (or your existing `testcases/` folder) and automation code in `tests/`.

## 6. Execution log

| Field | Value |
|---|---|
| Date | Not run |
| Total cases (documented groups) | 9 |
| Expected pytest executions | 21 |
| Actual passed | Not run |
| Actual failed | Not run |
| Actual XFAIL | Not run |
| Defects / remarks | Fill after execution |
