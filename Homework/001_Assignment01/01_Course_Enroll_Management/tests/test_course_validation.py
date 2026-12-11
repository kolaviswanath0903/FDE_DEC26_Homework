import pytest

from testdata.enrollment_payloads import COURSE_FEES, unique_email
from utilities.assertions import assert_status


@pytest.mark.parametrize("course, fee", COURSE_FEES.items())
def test_course_fee_validation_accepts_full_fee(client, course, fee):
    payload = {
        "student_name": "Fee Validation",
        "email": unique_email("coursefee"),
        "course": course,
        "fee_paid": fee,
    }
    response = client.post("/enrollments", json=payload)
    assert_status(response, 201)


@pytest.mark.parametrize(
    ("course", "fee"),
    [
        ("FastAPI", 10001),
        ("Playwright", 12001),
        ("Data Science", 15001),
        ("Generative AI", 18001),
        ("Python", 20001),
    ],
)
def test_fee_cannot_exceed_course_fee(client, course, fee):
    payload = {
        "student_name": "Fee Too High",
        "email": unique_email("overfee"),
        "course": course,
        "fee_paid": fee,
    }
    response = client.post("/enrollments", json=payload)
    assert_status(response, 400)


@pytest.mark.parametrize("status_value", ["Active", "Completed", "Cancelled"])
def test_valid_status_values_in_put(client, status_value):
    fee = 10000 if status_value == "Completed" else 5000
    payload = {
        "student_name": "Status Student",
        "email": unique_email("status"),
        "course": "FastAPI",
        "fee_paid": fee,
        "status": status_value,
    }
    response = client.put("/enrollments/1001", json=payload)
    assert_status(response, 200)
