"""Positive and negative automated tests for the inventory API."""

import pytest


def send_case(client, test_case):
    """Send an API request using the data mapped to its test case ID."""
    request_options = {}
    if test_case["request_data"] is not None:
        request_options["json"] = test_case["request_data"]

    return client.request(
        test_case["method"],
        test_case["endpoint"],
        **request_options
    )


@pytest.mark.scenario("Product listing and filtering")
@pytest.mark.test_case("TC-GET-001: list all products")
def test_get_all_products(client, case_data):
    test_case = case_data("TC-GET-001")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert [product["product_id"] for product in response.json()] == [
        201,
        202,
        203,
    ]


@pytest.mark.scenario("Product listing and filtering")
@pytest.mark.test_case("TC-GET-002: filter category without case sensitivity")
def test_filter_products_by_category_case_insensitive(client, case_data):
    test_case = case_data("TC-GET-002")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert [product["product_id"] for product in response.json()] == [201, 202]


@pytest.mark.scenario("Product listing and filtering")
@pytest.mark.test_case("TC-GET-003: include only low-stock products")
def test_filter_low_stock_products(client, case_data):
    test_case = case_data("TC-GET-003")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert [product["product_id"] for product in response.json()] == [202]


@pytest.mark.scenario("Product listing and filtering")
@pytest.mark.test_case("TC-GET-004: exclude low-stock products")
def test_filter_products_that_are_not_low_stock(client, case_data):
    test_case = case_data("TC-GET-004")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert [product["product_id"] for product in response.json()] == [201, 203]


@pytest.mark.scenario("Product listing and filtering")
@pytest.mark.test_case("TC-GET-005: combine category and low-stock filters")
def test_combine_product_filters(client, case_data):
    test_case = case_data("TC-GET-005")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert [product["product_id"] for product in response.json()] == [202]


@pytest.mark.scenario("Product lookup")
@pytest.mark.test_case("TC-GET-006: find a product by ID")
def test_get_product_by_id(client, case_data):
    test_case = case_data("TC-GET-006")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert response.json()["product_name"] == "Keyboard"


@pytest.mark.scenario("Product lookup")
@pytest.mark.test_case("TC-GET-007: unknown product ID returns not found")
@pytest.mark.test_case_type("Negative")
def test_get_missing_product(client, case_data):
    test_case = case_data("TC-GET-007")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Product creation")
@pytest.mark.test_case("TC-POST-001: create product and generate ID")
def test_create_product(client, case_data, read_csv_records):
    test_case = case_data("TC-POST-001")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert response.json()["product_id"] == 204
    assert response.json()["product_name"] == test_case["request_data"]["product_name"]
    assert read_csv_records()[-1]["product_name"] == test_case["request_data"]["product_name"]


@pytest.mark.scenario("Product creation")
@pytest.mark.test_case("TC-POST-002: reject duplicate name regardless of case")
@pytest.mark.test_case_type("Negative")
def test_create_product_with_duplicate_name(client, case_data):
    test_case = case_data("TC-POST-002")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Product creation validation")
@pytest.mark.test_case("TC-POST-003: reject invalid product fields")
@pytest.mark.test_case_type("Negative")
@pytest.mark.parametrize(
    "case_id",
    [
        "TC-POST-003-empty-product-name",
        "TC-POST-003-empty-category",
        "TC-POST-003-zero-unit-price",
        "TC-POST-003-negative-unit-price",
        "TC-POST-003-negative-quantity",
        "TC-POST-003-negative-reorder-level",
    ],
)
def test_create_product_with_invalid_fields(client, case_id, case_data):
    test_case = case_data(case_id)
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Full product update")
@pytest.mark.test_case("TC-PUT-001: replace fields and preserve product ID")
def test_replace_product(client, case_data):
    test_case = case_data("TC-PUT-001")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert response.json() == {
        "product_id": 201,
        **test_case["request_data"],
    }


@pytest.mark.scenario("Full product update")
@pytest.mark.test_case("TC-PUT-002: missing product returns not found")
@pytest.mark.test_case_type("Negative")
def test_replace_missing_product(client, case_data):
    test_case = case_data("TC-PUT-002")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Full product update")
@pytest.mark.test_case("TC-PUT-003: reject duplicate name")
@pytest.mark.test_case_type("Negative")
def test_replace_product_with_duplicate_name(client, case_data):
    test_case = case_data("TC-PUT-003")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Full product update validation")
@pytest.mark.test_case("TC-PUT-004: required product fields are validated")
@pytest.mark.test_case_type("Negative")
def test_replace_product_requires_all_fields(client, case_data):
    test_case = case_data("TC-PUT-004")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Partial product update")
@pytest.mark.test_case("TC-PATCH-001: update only supplied fields")
def test_patch_product_preserves_unsupplied_fields(client, case_data, read_csv_records):
    test_case = case_data("TC-PATCH-001")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert response.json()["unit_price"] == test_case["request_data"]["unit_price"]
    assert response.json()["quantity"] == 15
    assert read_csv_records()[0]["unit_price"] == "2500.0"


@pytest.mark.scenario("Partial product update")
@pytest.mark.test_case("TC-PATCH-002: missing product returns not found")
@pytest.mark.test_case_type("Negative")
def test_patch_missing_product(client, case_data):
    test_case = case_data("TC-PATCH-002")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Partial product update")
@pytest.mark.test_case("TC-PATCH-003: reject duplicate product name")
@pytest.mark.test_case_type("Negative")
def test_patch_product_with_duplicate_name(client, case_data):
    test_case = case_data("TC-PATCH-003")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Partial product update validation")
@pytest.mark.test_case("TC-PATCH-004: reject invalid supplied fields")
@pytest.mark.test_case_type("Negative")
@pytest.mark.parametrize(
    "case_id",
    [
        "TC-PATCH-004-empty-product-name",
        "TC-PATCH-004-empty-category",
        "TC-PATCH-004-null-category",
        "TC-PATCH-004-zero-unit-price",
        "TC-PATCH-004-negative-quantity",
        "TC-PATCH-004-negative-reorder-level",
    ],
)
def test_patch_product_with_invalid_fields(client, case_id, case_data):
    test_case = case_data(case_id)
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Product deletion")
@pytest.mark.test_case("TC-DELETE-001: reject deletion while stock remains")
@pytest.mark.test_case_type("Negative")
def test_delete_product_with_stock(client, case_data):
    test_case = case_data("TC-DELETE-001")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert client.get("/products/201").status_code == 200


@pytest.mark.scenario("Product deletion")
@pytest.mark.test_case("TC-DELETE-002: delete product with zero quantity")
def test_delete_product_with_zero_quantity(client, case_data):
    test_case = case_data("TC-DELETE-002")
    setup_response = client.patch(
        test_case["endpoint"],
        json=test_case["setup_request_data"],
    )
    assert setup_response.status_code == 200

    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert client.get("/products/202").status_code == 404


@pytest.mark.scenario("Product deletion")
@pytest.mark.test_case("TC-DELETE-003: unknown product returns not found")
@pytest.mark.test_case_type("Negative")
def test_delete_missing_product(client, case_data):
    test_case = case_data("TC-DELETE-003")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Product sale")
@pytest.mark.test_case("TC-SELL-001: sell stock and persist the sale")
def test_sell_product_updates_stock_and_total(client, case_data, read_csv_records):
    test_case = case_data("TC-SELL-001")
    response = send_case(client, test_case)
    sold_quantity = test_case["request_data"]["quantity"]

    assert response.status_code == test_case["expected_status"]
    assert response.json() == {
        "product_id": 201,
        "sold_quantity": sold_quantity,
        "remaining_quantity": 15 - sold_quantity,
        "total_amount": 800 * sold_quantity,
    }
    assert read_csv_records()[0]["quantity"] == str(15 - sold_quantity)


@pytest.mark.scenario("Product sale")
@pytest.mark.test_case("TC-SELL-002: reject sale above available stock")
@pytest.mark.test_case_type("Negative")
def test_sell_more_than_available_stock(client, case_data):
    test_case = case_data("TC-SELL-002")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
    assert client.get("/products/201").json()["quantity"] == 15


@pytest.mark.scenario("Product sale")
@pytest.mark.test_case("TC-SELL-003: missing product returns not found")
@pytest.mark.test_case_type("Negative")
def test_sell_missing_product(client, case_data):
    test_case = case_data("TC-SELL-003")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Product sale validation")
@pytest.mark.test_case("TC-SELL-004: sell quantity must be positive integer")
@pytest.mark.test_case_type("Negative")
@pytest.mark.parametrize(
    "case_id",
    [
        "TC-SELL-004-zero",
        "TC-SELL-004-negative",
        "TC-SELL-004-fractional",
    ],
)
def test_sell_with_invalid_quantity(client, case_id, case_data):
    test_case = case_data(case_id)
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Product restock")
@pytest.mark.test_case("TC-RESTOCK-001: add stock to existing quantity")
def test_restock_adds_to_current_stock(client, case_data, read_csv_records):
    test_case = case_data("TC-RESTOCK-001")
    response = send_case(client, test_case)
    added_quantity = test_case["request_data"]["quantity"]

    assert response.status_code == test_case["expected_status"]
    assert response.json() == {
        "product_id": 202,
        "added_quantity": added_quantity,
        "new_quantity": 4 + added_quantity,
    }
    assert read_csv_records()[1]["quantity"] == str(4 + added_quantity)


@pytest.mark.scenario("Product restock")
@pytest.mark.test_case("TC-RESTOCK-002: missing product returns not found")
@pytest.mark.test_case_type("Negative")
def test_restock_missing_product(client, case_data):
    test_case = case_data("TC-RESTOCK-002")
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]


@pytest.mark.scenario("Product restock validation")
@pytest.mark.test_case("TC-RESTOCK-003: restock quantity must be positive integer")
@pytest.mark.test_case_type("Negative")
@pytest.mark.parametrize(
    "case_id",
    [
        "TC-RESTOCK-003-zero",
        "TC-RESTOCK-003-negative",
        "TC-RESTOCK-003-fractional",
    ],
)
def test_restock_with_invalid_quantity(client, case_id, case_data):
    test_case = case_data(case_id)
    response = send_case(client, test_case)

    assert response.status_code == test_case["expected_status"]
