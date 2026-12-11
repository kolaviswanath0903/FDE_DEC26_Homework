"""Read and write inventory data stored in a CSV file."""

import csv
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


INVENTORY_FILE = (
    Path(__file__).resolve().parent.parent / "data" / "inventory.csv"
)
CSV_FIELDS = [
    "product_id",
    "product_name",
    "category",
    "unit_price",
    "quantity",
    "reorder_level",
]
INITIAL_PRODUCTS = [
    {
        "product_id": 201,
        "product_name": "Keyboard",
        "category": "Accessories",
        "unit_price": 800,
        "quantity": 15,
        "reorder_level": 5,
    },
    {
        "product_id": 202,
        "product_name": "Mouse",
        "category": "Accessories",
        "unit_price": 450,
        "quantity": 4,
        "reorder_level": 5,
    },
    {
        "product_id": 203,
        "product_name": "Monitor",
        "category": "Displays",
        "unit_price": 9500,
        "quantity": 8,
        "reorder_level": 2,
    },
]


def _create_inventory_file() -> None:
    """Create the data directory and seeded CSV if the file is missing."""
    INVENTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not INVENTORY_FILE.exists():
        write_inventory(INITIAL_PRODUCTS)


def read_inventory() -> List[Dict[str, Any]]:
    """Read all inventory rows and convert numeric columns to numbers."""
    _create_inventory_file()

    products: List[Dict[str, Any]] = []
    with INVENTORY_FILE.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            products.append(
                {
                    "product_id": int(row["product_id"]),
                    "product_name": row["product_name"],
                    "category": row["category"],
                    "unit_price": float(row["unit_price"]),
                    "quantity": int(row["quantity"]),
                    "reorder_level": int(row["reorder_level"]),
                }
            )
    return products


def write_inventory(products: List[Dict[str, Any]]) -> None:
    """Replace the CSV contents with the supplied inventory rows."""
    INVENTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with INVENTORY_FILE.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(products)


def generate_product_id(products: List[Dict[str, Any]]) -> int:
    """Return the next ID after the largest ID in the inventory."""
    if not products:
        return 201
    return max(int(product["product_id"]) for product in products) + 1


def find_product_by_id(
    products: List[Dict[str, Any]], product_id: Union[int, str]
) -> Optional[Dict[str, Any]]:
    """Find and return a product by ID, or return None when it is absent."""
    requested_id = int(product_id)
    for product in products:
        if int(product["product_id"]) == requested_id:
            return product
    return None


def find_product_by_name(
    products: List[Dict[str, Any]], product_name: str
) -> Optional[Dict[str, Any]]:
    """Find a product by name without regard to letter case."""
    requested_name = product_name.strip().casefold()
    for product in products:
        if product["product_name"].strip().casefold() == requested_name:
            return product
    return None
