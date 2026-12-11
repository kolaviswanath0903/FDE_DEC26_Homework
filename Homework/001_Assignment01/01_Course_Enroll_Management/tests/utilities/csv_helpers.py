import csv


def read_csv(csv_path):
    with open(csv_path, "r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def find_record(records, enrollment_id):
    return next(
        (row for row in records if int(row["Enrollment_Id"]) == enrollment_id),
        None,
    )
