# storage.py
import csv
import os

FILE_NAME = "attendance.csv"


def save_attendance(data):
    existing_records = set()

    if os.path.isfile(FILE_NAME):
        with open(FILE_NAME, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = (row["Name"], row["Date"])
                existing_records.add(key)

    with open(FILE_NAME, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not existing_records:
            writer.writerow(["Name", "Date", "TODO", "EOD", "Attendance"])

        for name, dates in data.items():
            for date, status in dates.items():

                key = (name, date)

                if key in existing_records:
                    continue

                attendance = "PRESENT" if status["todo"] and status["eod"] else "ABSENT"

                writer.writerow([
                    name,
                    date,
                    status["todo"],
                    status["eod"],
                    attendance
                ])