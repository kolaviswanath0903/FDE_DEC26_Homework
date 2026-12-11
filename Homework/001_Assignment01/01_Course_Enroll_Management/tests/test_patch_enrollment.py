import pytest

from testdata.enrollment_payloads import unique_email
from utilities.assertions import assert_error_detail, assert_status
from utilities.csv_helpers import find_record, read_csv


@pytest.mark.parametrize(
    ("payload", "field", "expected"),
    [
        ({"fee_paid": 7000}, "Fee_Paid_Amount", "7000"),
        ({"course": "Python"}, "Course_Name", "Python"),
        ({"status": "Active"}, "Status", "Active"),
        ({"email": unique_email("patch_update")}, "Student_Email", None),
    ],
)
def test_patch_updates_single_field(client, isolated_csv, payload, field, expected):
    before = find_record(read_csv(isolated_csv), 1001)
    response = client.patch("/enrollments/1001", json=payload)
    assert_status(response, 200)
    after = find_record(read_csv(isolated_csv), 1001)

    if expected is not None:
        assert after[field] == expected
    else:
        assert after[field].lower() == payload["email"].lower()

    for key in before:
        if key not in ("Fee_Paid_Amount", "Course_Name", "Status", "Student_Email"):
            assert after[key] == before[key]


def test_patch_active_to_completed_success(client, isolated_csv):
    response = client.patch(
        "/enrollments/1001",
        json={"course": "FastAPI", "fee_paid": 10000, "status": "Completed"},
    )
    assert_status(response, 200)
    record = find_record(read_csv(isolated_csv), 1001)
    assert record["Fee_Paid_Amount"] == "10000"
    assert record["Status"] == "Completed"


@pytest.mark.parametrize(
    ("path", "payload", "detail", "status"),
    [
        ("not-an-id", {"fee_paid": 5000}, None, 422),
        ("9999", {"fee_paid": 5000}, "Enrollment not found", 404),
        ("1001", {"course": "Java"}, "Invalid course selected", 400),
        ("1001", {"fee_paid": -1}, "Fee paid cannot be negative", 400),
        ("1001", {"course": "Python", "fee_paid": 20001}, "Fee cannot exceed 20000", 400),
        ("1004", {"status": "Active"}, "Cancelled enrollment cannot be reactivated", 400),
        ("1004", {"status": "Completed", "fee_paid": 10000}, "Cancelled enrollment cannot be reactivated", 400),
        ("1001", {"status": "Suspended"}, "Invalid status", 400),
        ("1001", {"email": ""}, "Email cannot be empty", 400),
    ],
)
def test_patch_negative_cases(client, path, payload, detail, status):
    response = client.patch(f"/enrollments/{path}", json=payload)
    assert_status(response, status)
    if detail:
        assert_error_detail(response, detail)
