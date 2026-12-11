import pytest

from utilities.assertions import assert_status
from utilities.csv_helpers import find_record, read_csv


def test_delete_existing_record(client, isolated_csv):
    response = client.delete("/enrollments/1001")
    assert_status(response, 204)
    assert find_record(read_csv(isolated_csv), 1001) is None
    assert client.get("/enrollments/1001").status_code == 404


@pytest.mark.parametrize(
    ("path", "expected_status"),
    [
        ("not-an-id", 422),
        ("9999", 404),
    ],
)
def test_delete_invalid_or_missing_id(client, path, expected_status):
    response = client.delete(f"/enrollments/{path}")
    assert_status(response, expected_status)
