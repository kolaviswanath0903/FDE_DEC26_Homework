"""FastAPI endpoints for the electronics store inventory."""

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query, Response, status

from models.product import ProductCreate
from models.quantity_request import QuantityRequest
from models.update_product import ProductUpdate
from utils.file_handler import (
    find_product_by_id,
    generate_product_id,
    read_inventory,
    write_inventory,
)
from utils.validations import is_low_stock, validate_duplicate_product_name


app = FastAPI(
    title="Inventory and Stock Management API",
    description="Manage products and stock levels for a small electronics store.",
    version="1.0.0",
)


@app.get("/products")
def get_products(
    category: Optional[str] = Query(default=None),
    low_stock: Optional[bool] = Query(default=None),
) -> List[Dict[str, Any]]:
    """Return all products, optionally filtered by category and stock level."""
    products = read_inventory()

    if category is not None:
        requested_category = category.casefold()
        products = [
            product
            for product in products
            if product["category"].casefold() == requested_category
        ]

    if low_stock is not None:
        products = [
            product
            for product in products
            if is_low_stock(product) is low_stock
        ]

    return products


@app.get("/products/{product_id}")
def get_product(product_id: int) -> Dict[str, Any]:
    """Return one product, or report that its ID does not exist."""
    products = read_inventory()
    product = find_product_by_id(products, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )
    return product


@app.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(product_request: ProductCreate) -> Dict[str, Any]:
    """Add a product after checking that its name is unique."""
    products = read_inventory()
    product_data = product_request.dict()

    if validate_duplicate_product_name(products, product_data["product_name"]):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this name already exists.",
        )

    new_product = {
        "product_id": generate_product_id(products),
        **product_data,
    }
    products.append(new_product)
    write_inventory(products)
    return new_product


@app.put("/products/{product_id}")
def replace_product(
    product_id: int, product_request: ProductCreate
) -> Dict[str, Any]:
    """Replace all editable product fields while preserving its ID."""
    products = read_inventory()
    existing_product = find_product_by_id(products, product_id)
    if existing_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )

    product_data = product_request.dict()
    if validate_duplicate_product_name(
        products,
        product_data["product_name"],
        exclude_product_id=product_id,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this name already exists.",
        )

    updated_product = {"product_id": product_id, **product_data}
    product_index = products.index(existing_product)
    products[product_index] = updated_product
    write_inventory(products)
    return updated_product


@app.patch("/products/{product_id}")
def partially_update_product(
    product_id: int, product_request: ProductUpdate
) -> Dict[str, Any]:
    """Update only fields supplied in the request."""
    products = read_inventory()
    existing_product = find_product_by_id(products, product_id)
    if existing_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )

    update_fields = product_request.dict(exclude_unset=True)
    if any(value is None for value in update_fields.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Updated fields cannot be null.",
        )

    if "product_name" in update_fields and validate_duplicate_product_name(
        products,
        update_fields["product_name"],
        exclude_product_id=product_id,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this name already exists.",
        )

    existing_product.update(update_fields)
    write_inventory(products)
    return existing_product


@app.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_product(product_id: int) -> Response:
    """Delete a product only when it has no stock remaining."""
    products = read_inventory()
    product = find_product_by_id(products, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )
    if product["quantity"] > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product can be deleted only when its quantity is zero.",
        )

    products.remove(product)
    write_inventory(products)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/products/{product_id}/sell")
def sell_product(
    product_id: int, quantity_request: QuantityRequest
) -> Dict[str, Any]:
    """Subtract sold stock and return the sale total and remaining quantity."""
    products = read_inventory()
    product = find_product_by_id(products, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )

    sold_quantity = quantity_request.quantity
    if sold_quantity > product["quantity"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Requested quantity exceeds available stock.",
        )

    product["quantity"] -= sold_quantity
    write_inventory(products)
    return {
        "product_id": product_id,
        "sold_quantity": sold_quantity,
        "remaining_quantity": product["quantity"],
        "total_amount": sold_quantity * product["unit_price"],
    }


@app.post("/products/{product_id}/restock")
def restock_product(
    product_id: int, quantity_request: QuantityRequest
) -> Dict[str, int]:
    """Add the requested quantity to the product's current stock."""
    products = read_inventory()
    product = find_product_by_id(products, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )

    added_quantity = quantity_request.quantity
    product["quantity"] += added_quantity
    write_inventory(products)
    return {
        "product_id": product_id,
        "added_quantity": added_quantity,
        "new_quantity": product["quantity"],
    }
