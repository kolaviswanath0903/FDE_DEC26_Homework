def assert_status(response, expected_status):
    assert response.status_code == expected_status, (
        f"Expected {expected_status}, got {response.status_code}: "
        f"{response.text}"
    )


def assert_error_detail(response, detail):
    assert response.status_code in (400, 404, 409, 422)
    if response.status_code != 422:
        assert response.json()["detail"] == detail


def assert_record_matches(row, payload):
    assert row["Student_Name"] == payload["student_name"]
    assert row["Student_Email"].lower() == payload["email"].lower()
    assert row["Course_Name"] == payload["course"]
    assert int(row["Fee_Paid_Amount"]) == payload["fee_paid"]
