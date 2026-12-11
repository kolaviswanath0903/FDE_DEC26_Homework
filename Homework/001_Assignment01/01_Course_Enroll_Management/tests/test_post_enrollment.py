import pytest

from testdata.enrollment_payloads import VALID_PAYLOADS, valid_payload
from utilities.assertions import assert_error_detail, assert_record_matches, assert_status
from utilities.csv_helpers import find_record, read_csv


def test_create_enrollment_success(client, csv_records, isolated_csv):
    payload = valid_payload()
    response = client.post("/enrollments", json=payload)

    assert_status(response, 201)
    assert_record_matches(response.json(), payload)
    assert response.json()["Status"] == "Active"
    record = find_record(read_csv(isolated_csv), int(response.json()["Enrollment_Id"]))
    assert record is not None
    assert record["Status"] == "Active"


@pytest.mark.parametrize("payload", VALID_PAYLOADS)
def test_create_enrollment_with_each_valid_course(client, payload):
    response = client.post("/enrollments", json=payload)
    assert_status(response, 201)
    assert response.json()["Course_Name"] == payload["course"]


@pytest.mark.parametrize(
    ("payload", "detail"),
    [
        ({"student_name": "  ", "email": "a@example.com", "course": "FastAPI", "fee_paid": 1000},
         "Student name cannot be empty"),
        ({"student_name": "Test", "email": "", "course": "FastAPI", "fee_paid": 1000},
         "Email cannot be empty"),
        ({"student_name": "Test", "email": "bad-email", "course": "FastAPI", "fee_paid": 1000},
         "Invalid email format"),
        ({"student_name": "Test", "email": "test@example.com", "course": "Java", "fee_paid": 1000},
         "Invalid course selected"),
        ({"student_name": "Test", "email": "test@example.com", "course": "FastAPI", "fee_paid": -1},
         "Fee paid cannot be negative"),
        ({"student_name": "Test", "email": "test@example.com", "course": "FastAPI", "fee_paid": 10001},
         "Fee cannot exceed 10000"),
    ],
)
def test_post_rejects_invalid_payload(client, payload, detail):
    response = client.post("/enrollments", json=payload)
    assert_error_detail(response, detail)


def test_post_duplicate_email_case_insensitive(client):
    payload = valid_payload(email="aarav.sharma@example.com")
    response = client.post("/enrollments", json=payload)
    assert_status(response, 409)
    assert_error_detail(response, "Email already exists")
