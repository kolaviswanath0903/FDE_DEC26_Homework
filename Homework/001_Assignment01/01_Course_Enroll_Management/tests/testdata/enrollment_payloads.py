import itertools


email_counter = itertools.count(1)


def unique_email(prefix="testuser"):
    return f"{prefix}_{next(email_counter):03d}@example.com"


COURSE_FEES = {
    "FastAPI": 10000,
    "Playwright": 12000,
    "Data Science": 15000,
    "Generative AI": 18000,
    "Python": 20000,
}


def valid_payload(course="FastAPI", fee_paid=5000, **overrides):
    payload = {
        "student_name": "Test Student",
        "email": unique_email(),
        "course": course,
        "fee_paid": fee_paid,
    }
    payload.update(overrides)
    return payload


VALID_PAYLOADS = [
    {"student_name": "FastAPI Student", "email": unique_email("fastapi"), "course": "FastAPI", "fee_paid": 10000},
    {"student_name": "Playwright Student", "email": unique_email("playwright"), "course": "Playwright", "fee_paid": 12000},
    {"student_name": "Data Science Student", "email": unique_email("datascience"), "course": "Data Science", "fee_paid": 15000},
    {"student_name": "Generative AI Student", "email": unique_email("genai"), "course": "Generative AI", "fee_paid": 18000},
    {"student_name": "Python Student", "email": unique_email("python"), "course": "Python", "fee_paid": 20000},
]

INVALID_EMPTY_NAME_PAYLOAD = {"student_name": "   ", "email": unique_email("emptyname"), "course": "FastAPI", "fee_paid": 5000}
INVALID_EMPTY_EMAIL_PAYLOAD = {"student_name": "No Email", "email": "", "course": "FastAPI", "fee_paid": 5000}
INVALID_COURSE_PAYLOAD = {"student_name": "Invalid Course", "email": unique_email("badcourse"), "course": "Java", "fee_paid": 5000}
NEGATIVE_FEE_PAYLOAD = {"student_name": "Negative Fee", "email": unique_email("negative"), "course": "FastAPI", "fee_paid": -1}

UPDATE_PAYLOADS = {
    "active": {"student_name": "Updated Student", "email": unique_email("update"), "course": "Python", "fee_paid": 10000, "status": "Active"},
    "completed": {"student_name": "Completed Student", "email": unique_email("completed"), "course": "FastAPI", "fee_paid": 10000, "status": "Completed"},
}

PATCH_PAYLOADS = {
    "fee": {"fee_paid": 7000},
    "course": {"course": "Python"},
    "status": {"status": "Completed"},
    "email": {"email": unique_email("patched")},
}
