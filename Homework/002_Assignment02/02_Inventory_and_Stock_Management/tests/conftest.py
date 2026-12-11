"""Shared fixtures and CSV execution-report hooks for inventory API tests."""

import csv
from datetime import datetime, timedelta
from html import escape
import json
import shutil
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INITIAL_INVENTORY_FILE = PROJECT_ROOT / "data" / "inventory.csv"
TEST_INVENTORY_FILE = (
    PROJECT_ROOT / "tests" / "testdata" / "test_inventory.csv"
)
TEST_CASE_DATA_FILE = (
    PROJECT_ROOT / "tests" / "testdata" / "test_case_data.csv"
)
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from main import app  # noqa: E402
from utils import file_handler  # noqa: E402


_TEST_RESULTS = {}


@pytest.fixture
def isolated_inventory_file(monkeypatch):
    """Reset and use the persistent test CSV for this test."""
    TEST_INVENTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(INITIAL_INVENTORY_FILE, TEST_INVENTORY_FILE)
    monkeypatch.setattr(file_handler, "INVENTORY_FILE", TEST_INVENTORY_FILE)
    return TEST_INVENTORY_FILE


@pytest.fixture
def client(isolated_inventory_file):
    """Provide an in-process test client for the FastAPI application."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def read_csv_records(isolated_inventory_file):
    """Read the current rows in the test's inventory CSV."""
    def read_records():
        with isolated_inventory_file.open(
            "r", newline="", encoding="utf-8"
        ) as csv_file:
            return list(csv.DictReader(csv_file))

    return read_records


@pytest.fixture
def case_data():
    """Look up a test's input data and expected result by case ID."""
    with TEST_CASE_DATA_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as csv_file:
        rows = csv.DictReader(csv_file)
        test_cases = {}
        for row in rows:
            row["request_data"] = (
                json.loads(row["request_data"]) if row["request_data"] else None
            )
            row["setup_request_data"] = (
                json.loads(row["setup_request_data"])
                if row.get("setup_request_data")
                else None
            )
            row["expected_status"] = int(row["expected_status"])
            test_cases[row["test_case_id"]] = row

    def get_case(test_case_id):
        if test_case_id not in test_cases:
            raise KeyError(
                "No test data is mapped for test case ID: {}".format(
                    test_case_id
                )
            )
        return test_cases[test_case_id]

    return get_case


def pytest_configure(config):
    """Prepare a place to collect test results for the CSV report."""
    _TEST_RESULTS.clear()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Add scenario, case, and flow type labels to each test phase report."""
    outcome = yield
    report = outcome.get_result()

    scenario_marker = item.get_closest_marker("scenario")
    case_marker = item.get_closest_marker("test_case")
    case_type_marker = item.get_closest_marker("test_case_type")
    scenario = (
        str(scenario_marker.args[0])
        if scenario_marker and scenario_marker.args
        else "Uncategorized"
    )
    test_case = (
        str(case_marker.args[0])
        if case_marker and case_marker.args
        else item.name
    )
    test_case_type = (
        str(case_type_marker.args[0])
        if case_type_marker and case_type_marker.args
        else "Positive"
    )

    parameter_set = getattr(item, "callspec", None)
    if parameter_set is not None:
        mapped_case_id = parameter_set.params.get("case_id")
        if mapped_case_id is not None:
            test_case = str(mapped_case_id)
        else:
            test_case = "{} [{}]".format(test_case, parameter_set.id)

    report.user_properties.append(("test_scenario", scenario))
    report.user_properties.append(("test_case", test_case))
    report.user_properties.append(("test_case_type", test_case_type))


def pytest_runtest_logreport(report):
    """Collect each test result, including setup failures and skips."""
    if report.when != "call" and not report.failed and not report.skipped:
        return

    properties = dict(report.user_properties)
    if report.failed:
        result_status = "FAIL"
    elif report.skipped:
        result_status = "SKIP"
    else:
        result_status = "PASS"

    report_row = {
        "Test Scenario": properties.get("test_scenario", "Uncategorized"),
        "Test Case": properties.get("test_case", report.nodeid),
        "Test Case Type": properties.get("test_case_type", "Positive"),
        "Status": result_status,
    }

    existing_row = _TEST_RESULTS.get(report.nodeid)
    if existing_row is None or result_status == "FAIL":
        _TEST_RESULTS[report.nodeid] = report_row


def pytest_sessionfinish(session, exitstatus):
    """Write the collected results to CSV and browser-friendly HTML reports."""
    reports_directory = PROJECT_ROOT / "tests" / "reports"
    reports_directory.mkdir(parents=True, exist_ok=True)

    report_timestamp = datetime.now()
    report_stem = "test_execution_report_{}".format(
        report_timestamp.strftime("%d%m%Y_%H%M%S")
    )
    while (
        (reports_directory / (report_stem + ".csv")).exists()
        or (reports_directory / (report_stem + ".html")).exists()
    ):
        report_timestamp += timedelta(seconds=1)
        report_stem = "test_execution_report_{}".format(
            report_timestamp.strftime("%d%m%Y_%H%M%S")
        )

    csv_report = reports_directory / (report_stem + ".csv")
    with csv_report.open("w", newline="", encoding="utf-8") as csv_file:
        fieldnames = [
            "Test Scenario",
            "Test Case",
            "Test Case Type",
            "Status",
        ]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for result in _TEST_RESULTS.values():
            writer.writerow(result)

    counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}
    for result in _TEST_RESULTS.values():
        counts[result["Status"]] += 1

    table_rows = []
    for result in _TEST_RESULTS.values():
        table_rows.append(
            "<tr class=\"{status}\">"
            "<td>{scenario}</td><td>{test_case}</td><td>{case_type}</td>"
            "<td>{status_label}</td></tr>".format(
                status=escape(result["Status"].lower()),
                status_label=escape(result["Status"]),
                scenario=escape(result["Test Scenario"]),
                test_case=escape(result["Test Case"]),
                case_type=escape(result["Test Case Type"]),
            )
        )

    html_report = reports_directory / (report_stem + ".html")
    with html_report.open("w", encoding="utf-8") as html_file:
        html_file.write(
            """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Inventory API Test Execution Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; color: #24292f; }}
    h1 {{ margin-bottom: 0.5rem; }}
    .summary {{ margin: 1rem 0; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #d0d7de; padding: 0.65rem; text-align: left; }}
    th {{ background: #f6f8fa; }}
    .pass td:last-child {{ color: #1a7f37; font-weight: bold; }}
    .fail td:last-child {{ color: #cf222e; font-weight: bold; }}
    .skip td:last-child {{ color: #9a6700; font-weight: bold; }}
  </style>
</head>
<body>
  <h1>Inventory API Test Execution Report</h1>
  <p class="summary">
    Total: {total} &nbsp;|&nbsp; Passed: {passed} &nbsp;|&nbsp;
    Failed: {failed} &nbsp;|&nbsp; Skipped: {skipped}
  </p>
  <table>
    <thead>
      <tr><th>Test Scenario</th><th>Test Case</th>
      <th>Test Case Type</th><th>Status</th></tr>
    </thead>
    <tbody>
      {rows}
    </tbody>
  </table>
</body>
</html>
""".format(
                total=len(_TEST_RESULTS),
                passed=counts["PASS"],
                failed=counts["FAIL"],
                skipped=counts["SKIP"],
                rows="\n      ".join(table_rows),
            )
        )
