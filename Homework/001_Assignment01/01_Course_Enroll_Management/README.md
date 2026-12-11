# Course Enrollment Management API

A FastAPI application for managing course enrollments. Enrollment records are persisted to a CSV file, and the automated tests use FastAPI's in-process `TestClient`.

## Requirements

- Python 3.10 or later
- pip

## Setup

Open PowerShell in this project directory:

```powershell
cd "C:\Users\sidhe\Viswanath\AI - FDE - Test Leaf\Homework\001_Assignment01\01_Course_Enroll_Management"
```

Optionally create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the application

```powershell
python -m uvicorn main:app --reload
```

The API is available at <http://127.0.0.1:8000>. Interactive Swagger documentation is at <http://127.0.0.1:8000/docs>. Stop the development server with **Ctrl+C**.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | API welcome message |
| GET | `/enrollments` | List enrollments; supports optional filters |
| GET | `/enrollments/{enrollment_id}` | Retrieve one enrollment |
| POST | `/enrollments` | Create an enrollment |
| PUT | `/enrollments/{enrollment_id}` | Replace an enrollment's editable fields |
| PATCH | `/enrollments/{enrollment_id}` | Update only supplied fields |
| DELETE | `/enrollments/{enrollment_id}` | Delete an enrollment |

### List filters

`GET /enrollments` supports:

- `course`: exact course name; comma-separated values are supported.
- `status`: exact status; comma-separated values are supported.
- `search_Student_Name`: case-insensitive partial match on the student's name.

Filters can be combined. For example:

```text
GET /enrollments?course=FastAPI,Python&status=Active&search_Student_Name=ar
```

The list endpoint returns a `404` response when no records match.

### Create an enrollment

Send a JSON body with `student_name`, `email`, `course`, and `fee_paid`:

```json
{
  "student_name": "Divya",
  "email": "divya@example.com",
  "course": "FastAPI",
  "fee_paid": 5000
}
```

Successful requests return `201 Created`. New records always start with `Active` status.

## Business rules

- Student name and email cannot be blank; the API performs a basic email-format check.
- Email addresses must be unique, ignoring case.
- Allowed courses and maximum fees:

  | Course | Fee |
  | --- | ---: |
  | FastAPI | 10,000 |
  | Playwright | 12,000 |
  | Data Science | 15,000 |
  | Generative AI | 18,000 |
  | Python | 20,000 |

- Fee paid cannot be negative or higher than the selected course fee.
- Allowed statuses are `Active`, `Completed`, and `Cancelled`.
- An enrollment can be marked `Completed` only after the full course fee is paid.
- A `Cancelled` enrollment cannot transition to `Active` or `Completed`.
- A successful delete permanently removes the enrollment row from the CSV.

Validation errors generally return `400`, duplicate emails return `409`, missing enrollments return `404`, and invalid request types or missing required fields are rejected by FastAPI/Pydantic with `422`.

## CSV storage

The application reads and writes `data/enrollments.csv`. Its header order is:

```text
Enrollment_Id,Student_Name,Student_Email,Course_Name,Fee_Paid_Amount,Status
```

CSV values are stored as text. IDs are generated from the highest ID currently in the file, starting at `1001` when there are no rows. Because there is no separate durable ID counter, deleting the highest-numbered enrollment and then creating another could reuse that ID.

CSV storage is suitable for this exercise, but it does not coordinate concurrent writes. Simultaneous API updates could overwrite one another. A production system should use a transactional database (or, at minimum, file locking and atomic replacement).

## Run the tests

The tests call the application through `TestClient`; **the Uvicorn server does not need to be running**. Each test copies the source CSV into a per-test temporary directory and patches `main.CSV_FILE` to use that copy. The original `data/enrollments.csv` is not changed by test runs.

Run all tests:

```powershell
pytest -v
```

Run one test file:

```powershell
pytest tests\test_post_enrollment.py -v
```

Run a single test:

```powershell
pytest tests\test_post_enrollment.py::test_create_enrollment_success -v
```

Generate an HTML report:

```powershell
pytest -v --html=tests/reports/report.html
```

The suite and shared fixtures are under `tests/`. Additional testing notes are in [TEST_SUITE_README.md](TEST_SUITE_README.md).
