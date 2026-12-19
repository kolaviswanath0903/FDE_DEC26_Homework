import csv
from pathlib import Path

import pytest
import psycopg

import database

from dotenv import dotenv_values
from psycopg.conninfo import (
    conninfo_to_dict,
    make_conninfo
)


# ---------------------------------------
# STEP 1: Project file locations
# ---------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_FILE = (
    PROJECT_ROOT
    / "test_data"
    / "db_connection_test_data.csv"
)

MAIN_ENV = PROJECT_ROOT / ".env"

TEST_ENV = PROJECT_ROOT / "tests" / ".env.test"


# ---------------------------------------
# STEP 2: Read CSV test data
# ---------------------------------------

def load_test_data():

    with open(
        CSV_FILE,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        return list(reader)


# ---------------------------------------
# STEP 3: Prepare test connection URL
# ---------------------------------------

def prepare_connection(test_case):

    main_config = dotenv_values(MAIN_ENV)

    test_config = dotenv_values(TEST_ENV)

    original_url = main_config.get("DATABASE_URL")

    expected = test_case["expected_result"]

    if expected == "VALUE_ERROR":
        return None

    if not original_url:
        raise ValueError(
            "Valid DATABASE_URL missing from .env"
        )

    connection_data = conninfo_to_dict(original_url)

    field = test_case["override_field"]

    if field != "NONE":

        test_key = test_case["test_data_key"]

        test_value = test_config.get(test_key)

        if not test_value:
            raise ValueError(
                f"Missing test data: {test_key}"
            )

        connection_data[field] = test_value

    connection_data["connect_timeout"] = 3

    return make_conninfo(**connection_data)


# ---------------------------------------
# STEP 4: Load test cases
# ---------------------------------------

TEST_CASES = load_test_data()


# ---------------------------------------
# STEP 5: Execute tests
# ---------------------------------------

@pytest.mark.parametrize(
    "test_case",
    TEST_CASES,
    ids=[
        row["test_case_id"]
        for row in TEST_CASES
    ]
)
def test_database_credentials(
    test_case,
    monkeypatch
):

    expected = test_case["expected_result"]

    test_url = prepare_connection(test_case)

    # Change configuration only for this test
    monkeypatch.setattr(
        database,
        "DATABASE_URL",
        test_url
    )

    if expected == "SUCCESS":

        conn = database.get_connection()

        try:
            assert not conn.closed

            with conn.cursor() as cursor:

                cursor.execute(
                    "SELECT current_database() AS db_name"
                )

                result = cursor.fetchone()

                assert result["db_name"] == "expensedb"

        finally:
            conn.close()

    elif expected == "CONNECTION_ERROR":

        with pytest.raises(
            psycopg.OperationalError
        ):

            conn = database.get_connection()

            # Close any unexpected successful connection
            conn.close()

    elif expected == "VALUE_ERROR":

        with pytest.raises(ValueError):

            database.get_connection()

    else:

        pytest.fail(
            "Unknown expected test result"
        )