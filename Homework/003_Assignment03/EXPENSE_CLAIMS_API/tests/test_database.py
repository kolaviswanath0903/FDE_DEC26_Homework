# Database Connection Test Cases
# Framework: pytest
# Database: PostgreSQL

import pytest
import psycopg

import database
from database import get_connection


# TC_DB_001
# Verify successful database connection

def test_database_connection():

    conn = get_connection()

    try:
        assert conn is not None
        assert conn.closed is False

    finally:
        conn.close()


# TC_DB_002
# Verify database can execute a SQL query

def test_database_query():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("SELECT 1 AS result")

            result = cursor.fetchone()

            assert result["result"] == 1

    finally:
        conn.close()


# TC_DB_003
# Verify connection is established
# with the correct database

def test_database_name():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                "SELECT current_database() AS db_name"
            )

            result = cursor.fetchone()

            assert result["db_name"] == "expensedb"

    finally:
        conn.close()


# TC_DB_004
# Verify database records are
# returned as dictionaries

def test_dictionary_row():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                "SELECT 100 AS id, 'Test' AS employee"
            )

            result = cursor.fetchone()

            assert isinstance(result, dict)

            assert result["id"] == 100

            assert result["employee"] == "Test"

    finally:
        conn.close()


# TC_DB_005
# Verify missing DATABASE_URL
# raises a ValueError

def test_missing_database_url(monkeypatch):

    monkeypatch.setattr(
        database,
        "DATABASE_URL",
        None
    )

    with pytest.raises(ValueError):

        database.get_connection()


# TC_DB_006
# Simulate PostgreSQL connection failure

def test_connection_failure(monkeypatch):

    def mock_connect(*args, **kwargs):

        raise psycopg.OperationalError(
            "Simulated database connection failure"
        )

    monkeypatch.setattr(
        database.psycopg,
        "connect",
        mock_connect
    )

    with pytest.raises(psycopg.OperationalError):

        database.get_connection()


# TC_DB_007
# Verify connection can be closed

def test_database_connection_close():

    conn = get_connection()

    assert conn.closed is False

    conn.close()

    assert conn.closed is True