import pytest

from utilities.assertions import assert_error_detail, assert_status


def test_home(client):
    response = client.get("/")
    assert_status(response, 200)
    assert response.json() == {"message": "Course Enrollment Management API"}


def test_get_all_enrollments(client):
    response = client.get("/enrollments")
    assert_status(response, 200)
    assert response.json()["total_records"] == 20
    assert len(response.json()["data"]) == 20


@pytest.mark.parametrize(
    ("params", "expected_count"),
    [
        ({"course": "FastAPI"}, 3),
        ({"course": "FastAPI, Python"}, 7),
        ({"status": "Active"}, 7),
        ({"status": "Active, Cancelled"}, 12),
        ({"course": "FastAPI", "status": "Active"}, 1),
        ({"search_Student_Name": "sharma"}, 1),
    ],
)
def test_get_search_combinations(client, params, expected_count):
    response = client.get("/enrollments", params=params)
    assert_status(response, 200)
    assert response.json()["total_records"] == expected_count


def test_get_search_no_records(client):
    response = client.get("/enrollments", params={"search_Student_Name": "Nobody Here"})
    assert_status(response, 404)
    assert_error_detail(response, "Invalid search criteria or no records available.")


def test_get_enrollment_by_valid_id(client):
    response = client.get("/enrollments/1001")
    assert_status(response, 200)
    assert response.json()["Enrollment_Id"] == "1001"


@pytest.mark.parametrize(
    ("path", "expected_status"),
    [
        ("not-an-id", 422),
        ("9999", 404),
    ],
)
def test_get_enrollment_invalid_or_missing_id(client, path, expected_status):
    response = client.get(f"/enrollments/{path}")
    assert_status(response, expected_status)
