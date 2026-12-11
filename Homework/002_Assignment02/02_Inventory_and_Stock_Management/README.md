# Inventory and Stock Management

## Project overview

A beginner-friendly FastAPI application for managing products and stock at a
small electronics store. Product information is stored in a CSV file, so
inventory changes persist after the server restarts.

## Folder structure

```text
02_Inventory_and_Stock_Management/
├── main.py
├── data/
│   └── inventory.csv
├── models/
│   ├── product.py
│   ├── update_product.py
│   └── quantity_request.py
├── utils/
│   ├── file_handler.py
│   └── validations.py
├── requirements.txt
└── README.md
```

## Set up and run on Windows

Run these commands from the `02_Inventory_and_Stock_Management` folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Alternatively, install the packages directly:

```powershell
pip install fastapi uvicorn
```

Start the development server:

```powershell
uvicorn main:app --reload
```

Open the interactive Swagger UI at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Endpoint summary

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/products` | List all products. Optional `category` and `low_stock` query parameters filter the results. |
| GET | `/products/{product_id}` | Get one product by ID. |
| POST | `/products` | Add a product; the server generates its ID. |
| PUT | `/products/{product_id}` | Replace all product fields while preserving its ID. |
| PATCH | `/products/{product_id}` | Update only the supplied product fields. |
| DELETE | `/products/{product_id}` | Delete a product only when its quantity is zero. |
| POST | `/products/{product_id}/sell` | Sell a positive quantity and return the sale total and remaining stock. |
| POST | `/products/{product_id}/restock` | Add a positive quantity to the current stock. |

For `GET /products`, `category` is matched exactly without regard to case.
Set `low_stock=true` to return products at or below their reorder level, or
`low_stock=false` to return the remaining products. Both filters can be used
together.

## Business rules

- Product names and categories cannot be empty.
- Product names must be unique, ignoring case.
- Unit price must be greater than zero.
- Quantity and reorder level must be zero or greater.
- A product is low stock when `quantity <= reorder_level`.
- Sell and restock quantities must be positive integers.
- A sale cannot exceed the available quantity; successful sales subtract stock.
- Restocking adds to the current quantity.
- Deletion is allowed only when quantity is zero; otherwise the API returns
  `409 Conflict`.
- Missing products return `404 Not Found`; invalid request data returns
  `422 Validation Error`.

## CSV storage

Inventory is stored in `data/inventory.csv` with this header order:

```csv
product_id,product_name,category,unit_price,quantity,reorder_level
```

The CSV utility reads and writes this file for inventory operations. If the
file is missing, it is created with the initial sample products. Successful
changes are written to the CSV, preserving inventory across server restarts.

## Automated tests

The pytest suite uses the persistent
`tests/testdata/test_inventory.csv` file, so you can inspect it while tests
run and after they finish. Before each test, it is reset from
`data/inventory.csv`; API changes during a test are written to this test CSV,
not the application's inventory.

Request data is stored in `tests/testdata/test_case_data.csv`, mapped by
`test_case_id`. Each row includes the positive/negative case type, HTTP method,
endpoint, request data, and expected status. Parameterized validation cases
have their own IDs and rows.

Install the project and test dependencies, then run the suite from this
project folder:

```powershell
pip install -r requirements.txt
pytest -v
```

After each test run, the suite updates two execution reports in
`tests/reports/`:

- `test_execution_report_DDMMYYYY_HHMMSS.html` — open this file in a browser
  to view the run summary and each test's scenario, case, case type
  (`Positive` or `Negative`), and status (`PASS`, `FAIL`, or `SKIP`).
- `test_execution_report_DDMMYYYY_HHMMSS.csv` — the same test results in
  spreadsheet-friendly format.

Each run gets a timestamped filename so previous reports are retained.
