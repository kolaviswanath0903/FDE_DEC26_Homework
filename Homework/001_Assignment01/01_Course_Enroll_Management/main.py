from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel
from typing import Optional
import csv
import os

app = FastAPI(title="Course Enrollment Management API")

CSV_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "data",
    "enrollments.csv"
)

COURSE_FEES = {
    "FastAPI": 10000,
    "Playwright": 12000,
    "Data Science": 15000,
    "Generative AI": 18000,
    "Python": 20000
}


# -----------------------------
# Pydantic Models
# -----------------------------

class EnrollmentCreate(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int


class EnrollmentUpdate(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int
    status: str


class EnrollmentPatch(BaseModel):
    student_name: Optional[str] = None
    email: Optional[str] = None
    course: Optional[str] = None
    fee_paid: Optional[int] = None
    status: Optional[str] = None


# -----------------------------
# CSV Helper Functions
# -----------------------------

def read_data():
    records = []

    if not os.path.exists(CSV_FILE):
        return records

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file, skipinitialspace=True)

        for row in reader:
            records.append(row)

    return records


def write_data(records):
    headers = [
        "Enrollment_Id",
        "Student_Name",
        "Student_Email",
        "Course_Name",
        "Fee_Paid_Amount",
        "Status"
    ]

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)


def generate_id(records):

    if len(records) == 0:
        return 1001

    ids = [int(row["Enrollment_Id"]) for row in records]

    return max(ids) + 1


# -----------------------------
# Validation Functions
# -----------------------------

def validate_course(course):

    if course not in COURSE_FEES:
        raise HTTPException(
            status_code=400,
            detail="Invalid course selected"
        )


def validate_student_name(name):

    if not name.strip():
        raise HTTPException(
            status_code=400,
            detail="Student name cannot be empty"
        )


def validate_fee(course, fee):

    if fee < 0:
        raise HTTPException(
            status_code=400,
            detail="Fee paid cannot be negative"
        )

    if fee > COURSE_FEES[course]:
        raise HTTPException(
            status_code=400,
            detail=f"Fee cannot exceed {COURSE_FEES[course]}"
        )


def check_duplicate_email(email, records, current_id=None):

    for row in records:

        same_email = (
            row["Student_Email"].lower() == email.lower()
        )

        if current_id is None:
            if same_email:
                raise HTTPException(
                    status_code=409,
                    detail="Email already exists"
                )

        else:
            if (
                same_email
                and int(row["Enrollment_Id"]) != current_id
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Email already exists"
                )

def validate_email(email):

    email = email.strip()

    if email == "":
        raise HTTPException(
            status_code=400,
            detail="Email cannot be empty"
        )

    if "@" not in email:
        raise HTTPException(
            status_code=400,
            detail="Invalid email format"
        )

    if "." not in email:
        raise HTTPException(
            status_code=400,
            detail="Invalid email format"
        )

    if email.startswith("@"):
        raise HTTPException(
            status_code=400,
            detail="Invalid email format"
        )

    if email.endswith("@"):
        raise HTTPException(
            status_code=400,
            detail="Invalid email format"
        )

def validate_status_transition(
        old_status,
        new_status,
        course,
        fee_paid):

    # Cancelled cannot become Active or Completed

    if old_status == "Cancelled":

        if new_status in ["Active", "Completed"]:
            raise HTTPException(
                status_code=400,
                detail="Cancelled enrollment cannot be reactivated"
            )

    # Completed requires full fee

    if new_status == "Completed":

        if fee_paid != COURSE_FEES[course]:
            raise HTTPException(
                status_code=400,
                detail="Completed status requires full course fee payment"
            )


def validate_status(status_value):
    if status_value not in ["Active", "Completed", "Cancelled"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )


# -----------------------------
# Home
# -----------------------------

@app.get("/")
def home():

    return {
        "message": "Course Enrollment Management API"
    }


# -----------------------------
# GET All Enrollments
# -----------------------------

@app.get("/enrollments")
def get_enrollments(
        course: Optional[str] = Query(
        None,
        description="Enter one or more courses separated by commas. Example: AAA,BBB"),
        status: Optional[str] = Query(
        None,
        description="Enter one or more statuses separated by commas. Example: AAA,BBB"),
        search_Student_Name: Optional[str] = None):

    records = read_data()

    if course:

        course_list = [
        c.strip().lower()
        for c in course.split(",")
        ]

        records = [
            row for row in records
            if row["Course_Name"].lower() in course_list
        ]

    if status:

        status_list = [
        s.strip().lower()
        for s in status.split(",")
        ]

        records = [
            row for row in records
            if row["Status"].lower() in status_list
        ]

    if search_Student_Name:
        records = [
            row for row in records
            if search_Student_Name.lower()
            in row["Student_Name"].lower()
        ]

    if len(records) == 0:
        raise HTTPException(
        status_code=404,
        detail="Invalid search criteria or no records available."
    )

    return {
        "message": "Records found",
        "total_records": len(records),
        "data": records
    }
# -----------------------------
# GET By ID
# -----------------------------

@app.get("/enrollments/{enrollment_id}")
def get_enrollment(enrollment_id: int):

    records = read_data()

    for row in records:

        if int(row["Enrollment_Id"]) == enrollment_id:
            return row

    raise HTTPException(
        status_code=404,
        detail="Enrollment not found"
    )


# -----------------------------
# POST
# -----------------------------

@app.post("/enrollments", status_code=status.HTTP_201_CREATED)
def create_enrollment(enrollment: EnrollmentCreate):

    records = read_data()

    validate_student_name(enrollment.student_name)
    validate_email(enrollment.email)
    validate_course(enrollment.course)
    validate_fee(
        enrollment.course,
        enrollment.fee_paid
    )

    check_duplicate_email(
        enrollment.email,
        records
    )

    new_record = {
        "Enrollment_Id": str(generate_id(records)),
        "Student_Name": enrollment.student_name,
        "Student_Email": enrollment.email,
        "Course_Name": enrollment.course,
        "Fee_Paid_Amount": str(enrollment.fee_paid),
        "Status": "Active"
    }

    records.append(new_record)

    write_data(records)

    return new_record


# -----------------------------
# PUT
# -----------------------------

@app.put("/enrollments/{enrollment_id}")
def update_enrollment(
        enrollment_id: int,
        enrollment: EnrollmentUpdate):

    records = read_data()

    for row in records:

        if int(row["Enrollment_Id"]) == enrollment_id:

            validate_student_name(
                enrollment.student_name
            )

            validate_email(
                enrollment.email
        )

            validate_course(
                enrollment.course
            )

            validate_fee(
                enrollment.course,
                enrollment.fee_paid
            )

            check_duplicate_email(
                enrollment.email,
                records,
                enrollment_id
            )

            validate_status_transition(
                row["Status"],
                enrollment.status,
                enrollment.course,
                enrollment.fee_paid
            )
            validate_status(enrollment.status)

            row["Student_Name"] = enrollment.student_name
            row["Student_Email"] = enrollment.email
            row["Course_Name"] = enrollment.course
            row["Fee_Paid_Amount"] = str(
                enrollment.fee_paid
            )
            row["Status"] = enrollment.status

            write_data(records)

            return row

    raise HTTPException(
        status_code=404,
        detail="Enrollment not found"
    )


# -----------------------------
# PATCH
# -----------------------------

@app.patch("/enrollments/{enrollment_id}")
def patch_enrollment(
        enrollment_id: int,
        enrollment: EnrollmentPatch):

    records = read_data()

    for row in records:

        if int(row["Enrollment_Id"]) == enrollment_id:

            updated_name = (
                enrollment.student_name
                if enrollment.student_name is not None
                else row["Student_Name"]
            )

            updated_email = (
                enrollment.email
                if enrollment.email is not None
                else row["Student_Email"]
            )

            updated_course = (
                enrollment.course
                if enrollment.course is not None
                else row["Course_Name"]
            )

            updated_fee = (
                enrollment.fee_paid
                if enrollment.fee_paid is not None
                else int(row["Fee_Paid_Amount"])
            )

            updated_status = (
                enrollment.status
                if enrollment.status is not None
                else row["Status"]
            )

            validate_student_name(updated_name)

            validate_email(updated_email)

            validate_course(updated_course)

            validate_fee(
                updated_course,
                updated_fee
            )

            check_duplicate_email(
                updated_email,
                records,
                enrollment_id
            )

            validate_status_transition(
                row["Status"],
                updated_status,
                updated_course,
                updated_fee
            )
            validate_status(updated_status)

            row["Student_Name"] = updated_name
            row["Student_Email"] = updated_email
            row["Course_Name"] = updated_course
            row["Fee_Paid_Amount"] = str(updated_fee)
            row["Status"] = updated_status

            write_data(records)

            return row

    raise HTTPException(
        status_code=404,
        detail="Enrollment not found"
    )


# -----------------------------
# DELETE
# -----------------------------

@app.delete(
    "/enrollments/{enrollment_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_enrollment(enrollment_id: int):

    records = read_data()

    updated_records = []
    found = False

    for row in records:

        if int(row["Enrollment_Id"]) == enrollment_id:
            found = True
        else:
            updated_records.append(row)

    if not found:

        raise HTTPException(
            status_code=404,
            detail="Enrollment not found"
        )

    write_data(updated_records)

    return