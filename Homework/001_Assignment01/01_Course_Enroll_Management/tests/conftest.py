import csv
import shutil
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_CSV = PROJECT_ROOT / "data" / "enrollments.csv"

sys.path.insert(0, str(PROJECT_ROOT))
import main  # noqa: E402


@pytest.fixture
def isolated_csv(tmp_path, monkeypatch):
    """Give every test a private copy of the source CSV."""
    temporary_csv = tmp_path / "enrollments.csv"
    shutil.copyfile(SOURCE_CSV, temporary_csv)
    monkeypatch.setattr(main, "CSV_FILE", str(temporary_csv))
    return temporary_csv


@pytest.fixture
def client(isolated_csv):
    """Run API calls directly in-process with FastAPI TestClient."""
    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def csv_records(isolated_csv):
    def read_records():
        with isolated_csv.open("r", newline="", encoding="utf-8") as csv_file:
            return list(csv.DictReader(csv_file))
    return read_records
