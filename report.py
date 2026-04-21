# report.py
import csv
from datetime import datetime
from collections import defaultdict
from openpyxl import Workbook

FILE_NAME = "attendance.csv"


def generate_monthly_report():
    today = datetime.now()
    current_month = today.month
    current_year = today.year

    summary = defaultdict(lambda: {"present": 0, "absent": 0})

    # 🔹 Read CSV
    with open(FILE_NAME, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            name = row["Name"]
            date_str = row["Date"]
            status = row["Attendance"]

            date_obj = datetime.strptime(date_str, "%Y-%m-%d")

            # ✅ Filter current month
            if date_obj.month == current_month and date_obj.year == current_year:
                if status == "PRESENT":
                    summary[name]["present"] += 1
                else:
                    summary[name]["absent"] += 1

    # 🔹 Create Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Monthly Report"

    # Header
    ws.append(["Name", "Present Days", "Absent Days", "Total Days"])

    # Data
    for name, data in summary.items():
        present = data["present"]
        absent = data["absent"]
        total = present + absent

        ws.append([name, present, absent, total])

    # Save file
    file_name = f"attendance_report_{current_year}_{current_month}.xlsx"
    wb.save(file_name)

    print(f"\n📊 Report Generated: {file_name}")

if __name__ == "__main__":
    generate_monthly_report()