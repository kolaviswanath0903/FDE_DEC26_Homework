import pytest

from testdata.enrollment_payloads import unique_email
from utilities.assertions import assert_error_detail, assert_record_matches, assert_status
from utilities.csv_helpers import find_record, read_csv


def test_put_full_update_success(client, isolated_csv):
    payload = {
        "student_name": "Put Updated",
        "email": unique_email("put"),
        "course": "Python",
        "fee_paid": 20000,
        "status": "Active",
    }
    response = client.put("/enrollments/1001", json=payload)
    assert_status(response, 200)
    assert_record_matches(response.json(), payload)
    assert response.json()["Status"] == "Active"
    record = find_record(read_csv(isolated_csv), 1001)
    assert_record_matches(record, payload)


def test_put_active_to_completed_success(client):
    payload = {
        "student_name": "FastAPI Complete",
        "email": unique_email("complete"),
        "course": "FastAPI",
        "fee_paid": 10000,
        "status": "Completed",
    }
    response = client.put("/enrollments/1001", json=payload)
    assert_status(response, 200)
    assert response.json()["Status"] == "Completed"


@pytest.mark.parametrize(
    ("path", "payload", "detail", "status"),
    [
        ("9999", {"student_name": "Test", "email": "test@example.com", "course": "FastAPI", "fee_paid": 5000, "status": "Active"}, "Enrollment not found", 404),
        ("1001", {"student_name": "Test", "email": "ananya.iyer@example.com", "course": "FastAPI", "fee_paid": 5000, "status": "Active"}, "Email already exists", 409),
        ("1001", {"student_name": "Test", "email": "test@example.com", "course": "Java", "fee_paid": 5000, "status": "Active"}, "Invalid course selected", 400),
        ("1001", {"student_name": "Test", "email": "test@example.com", "course": "FastAPI", "fee_paid": -1, "status": "Active"}, "Fee paid cannot be negative", 400),
        ("1001", {"student_name": "Test", "email": "test@example.com", "course": "FastAPI", "fee_paid": 5000, "status": "Completed"}, "Completed status requires full course fee payment", 400),
        ("1004", {"student_name": "Test", "email": "diya.nair@example.com", "course": "FastAPI", "fee_paid": 5000, "status": "Active"}, "Cancelled enrollment cannot be reactivated", 400),
        ("1004", {"student_name": "Test", "email": "diya.nair@example.com", "course": "FastAPI", "fee_paid": 10000, "status": "Completed"}, "Cancelled enrollment cannot be reactivated", 400),
        ("1001", {"student_name": "Test", "email": "test@example.com", "course": "FastAPI", "fee_paid": 5000, "status": "Suspended"}, "Invalid status", 400),
    ],
)
def test_put_negative_cases(client, path, payload, detail, status):
    response = client.put(f"/enrollments/{path}", json=payload)
    assert_status(response, status)
    assert_error_detail(response, detail)
