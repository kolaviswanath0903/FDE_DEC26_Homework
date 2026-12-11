"""Validation helpers for inventory business rules."""

from typing import Any, Dict, List, Optional, Union


def validate_duplicate_product_name(
    products: List[Dict[str, Any]],
    product_name: str,
    exclude_product_id: Optional[Union[int, str]] = None,
) -> bool:
    """Return True if the name is already used by another product."""
    requested_name = product_name.strip().casefold()
    excluded_id = (
        int(exclude_product_id) if exclude_product_id is not None else None
    )

    for product in products:
        if excluded_id is not None and int(product["product_id"]) == excluded_id:
            continue
        if product["product_name"].strip().casefold() == requested_name:
            return True
    return False


def is_low_stock(product: Dict[str, Any]) -> bool:
    """Return True when the product quantity is at or below its reorder level."""
    return int(product["quantity"]) <= int(product["reorder_level"])
