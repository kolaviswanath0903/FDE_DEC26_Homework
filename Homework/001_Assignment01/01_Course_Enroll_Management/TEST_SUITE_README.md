# Course Enrollment API Test Suite

## Run commands

```powershell
cd "C:\Users\sidhe\Viswanath\AI - FDE - Test Leaf\Homework\001_Assignment01\01_Course_Enroll_Management"
pip install -r requirements.txt
pytest -v
pytest tests/test_post_enrollment.py -v
pytest tests/test_post_enrollment.py::test_create_enrollment_success -v
pytest -v --html=tests/reports/report.html
```

Every test copies `data/enrollments.csv` to a test-specific `tmp_path` file and monkeypatches `main.CSV_FILE`, so the source CSV is never modified. Each fixture instance is isolated and cleanup is handled by pytest.
