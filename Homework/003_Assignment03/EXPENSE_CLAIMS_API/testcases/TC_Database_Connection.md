# Expense Claims API: Database Connection Test Cases

**Module:** PostgreSQL Database Connection  
**Database:** `expensedb`  
**Framework:** pytest  
**Test scripts:** `tests/test_database.py`, `tests/test_database_credentials.py`

## Test Case Summary

| Group | Positive (+ve) | Negative (-ve) | Total |
|---|---:|---:|---:|
| A. Database connection and query validation | 5 | 2 | 7 |
| B. Data-driven credential validation | 1 | 5 | 6 |
| **Total** | **6** | **7** | **13** |

## A. Database Connection and Query Validation

| Test Case ID | Scenario | Expected Result | Type | Automation Test Function |
|---|---|---|---|---|
| TC_DB_001 | Valid database connection | Connection opens successfully | Positive | `test_database_connection` |
| TC_DB_002 | Execute `SELECT 1` | Query returns `1` | Positive | `test_database_query` |
| TC_DB_003 | Verify database name | `current_database()` returns `expensedb` | Positive | `test_database_name` |
| TC_DB_004 | Verify dictionary rows | Query result is a dictionary | Positive | `test_dictionary_row` |
| TC_DB_005 | Missing `DATABASE_URL` (monkeypatched) | `ValueError` raised | Negative | `test_missing_database_url` |
| TC_DB_006 | Simulated connection failure (mocked) | `psycopg.OperationalError` raised | Negative | `test_connection_failure` |
| TC_DB_007 | Close a valid connection | `conn.closed` becomes `True` | Positive | `test_database_connection_close` |

**Test script:** `tests/test_database.py`

## B. Data-Driven Connection Credential Validation

| Test Case ID | Scenario | Data Source | Field Overridden | Expected Result | Type |
|---|---|---|---|---|---|
| TC_DBC_001 | Valid credentials | Project `.env` | None | Successful connection to `expensedb` | Positive |
| TC_DBC_002 | Wrong username | `.env.test`: `WRONG_DB_USER` | `user` | Connection rejected | Negative |
| TC_DBC_003 | Wrong password | `.env.test`: `WRONG_DB_PASSWORD` | `password` | Authentication rejected | Negative |
| TC_DBC_004 | Wrong host | `.env.test`: `WRONG_DB_HOST` | `host` | Unable to connect at configured host | Negative |
| TC_DBC_005 | Wrong database name | `.env.test`: `WRONG_DB_NAME` | `dbname` | Nonexistent database rejected | Negative |
| TC_DBC_006 | Missing connection URL | Runtime test override (`None`) | Entire URL | `ValueError` raised | Negative |

**Test script:** `tests/test_database_credentials.py`  
**Test data:** `test_data/db_connection_test_data.csv`  
**Test environment:** `tests/.env.test`  

> **Important:** The credential-test IDs use the `TC_DBC_` prefix to avoid collisions with the original `TC_DB_` IDs. Update the CSV IDs accordingly. `TC_DB_005` and `TC_DBC_006` both check a missing URL, but in separate test suites.

### CSV test data mapping

| Test ID | `override_field` | `test_data_key` | `expected_result` |
|---|---|---|---|
| TC_DBC_001 | `NONE` | `NONE` | `SUCCESS` |
| TC_DBC_002 | `user` | `WRONG_DB_USER` | `CONNECTION_ERROR` |
| TC_DBC_003 | `password` | `WRONG_DB_PASSWORD` | `CONNECTION_ERROR` |
| TC_DBC_004 | `host` | `WRONG_DB_HOST` | `CONNECTION_ERROR` |
| TC_DBC_005 | `dbname` | `WRONG_DB_NAME` | `CONNECTION_ERROR` |
| TC_DBC_006 | `URL` | `NONE` | `VALUE_ERROR` |

## Execution

Run from the `EXPENSE_CLAIMS_API` project root with the virtual environment activated.

- Original connection checks: `python -m pytest tests/test_database.py -v`
- Data-driven credential checks: `python -m pytest tests/test_database_credentials.py -v`
- Both suites: `python -m pytest tests/test_database.py tests/test_database_credentials.py -v`

## Prerequisites and Notes

1. The project `.env` has a **valid** `DATABASE_URL` for a running PostgreSQL server and existing `expensedb` database.
2. `tests/.env.test` holds **dummy wrong inputs**, not a copy of actual passwords. Keep both environment files out of Git and submissions.
3. Credential tests should load the project `.env`, replace **one field at a time in memory**, then restore the original configuration. Do not overwrite the real `.env` file.
4. Negative connection tests pass when the expected failure occurs. A pass does **not** mean the wrong credentials worked.
5. The wrong-host case assumes the chosen address is unavailable. Choose a test host verified to be unreachable in your local environment. Connection failures may vary by operating system and PostgreSQL configuration.
6. The data-driven script from the earlier example uses `CONNECTION_ERROR` for negative cases, so it checks the exception class. Verifying the precise cause needs more specific exception/message/SQLSTATE assertions.
7. Both suites contain one missing-URL case. You may retain both for the requested 13-case inventory or remove one later to avoid redundant coverage.

## Execution Record (fill in after running)

| Metric | Value |
|---|---|
| Total planned | 13 |
| Positive planned | 6 |
| Negative planned | 7 |
| Passed | Not executed |
| Failed | Not executed |
| Run date | Not executed |
