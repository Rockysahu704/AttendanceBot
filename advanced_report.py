import csv
from datetime import datetime, timedelta
from collections import defaultdict
from openpyxl import Workbook

FILE_NAME = "attendance.csv"


def generate_employee_reports():
    data = defaultdict(list)

    # 🔹 Read CSV
    with open(FILE_NAME, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            name = row["Name"]
            date = row["Date"]
            todo = row["TODO"]
            eod = row["EOD"]

            data[name].append({
                "date": date,
                "todo": todo,
                "eod": eod
            })

    # 🔹 Process each employee
    for name, records in data.items():

        wb = Workbook()
        wb.remove(wb.active)

        monthly_data = defaultdict(list)

        # 🔹 Group by month
        for record in records:
            date_obj = datetime.strptime(record["date"], "%Y-%m-%d")
            month_key = date_obj.strftime("%Y-%m")   # 2026-04
            month_name = date_obj.strftime("%b")     # Apr

            monthly_data[month_key].append({
                **record,
                "month_name": month_name
            })

        # 🔹 Create sheet per month
        for month_key, recs in monthly_data.items():

            month_name = recs[0]["month_name"]
            ws = wb.create_sheet(title=month_name)

            ws.append(["Date", "TODO", "EOD", "Final Attendance"])

            # 🔹 Create lookup map
            record_map = {rec["date"]: rec for rec in recs}

            # 🔹 Get first day of month
            first_date = datetime.strptime(recs[0]["date"], "%Y-%m-%d").replace(day=1)

            # 🔹 Get last day
            today = datetime.now()

            if first_date.month == today.month and first_date.year == today.year:
                last_date = today
            else:
                # Get last day of that month
                if first_date.month == 12:
                    next_month = first_date.replace(year=first_date.year + 1, month=1, day=1)
                else:
                    next_month = first_date.replace(month=first_date.month + 1, day=1)

                last_date = next_month - timedelta(days=1)

            # 🔹 Loop all dates
            current_date = first_date

            while current_date <= last_date:
                date_str = current_date.strftime("%Y-%m-%d")

                # ✅ Sunday
                if current_date.weekday() == 6:
                    ws.append([date_str, "-", "-", "Sunday Holiday"])

                elif date_str in record_map:
                    rec = record_map[date_str]

                    todo = rec["todo"] == "True"
                    eod = rec["eod"] == "True"

                    final = "PRESENT" if (todo and eod) else "ABSENT"

                    ws.append([
                        date_str,
                        "Yes" if todo else "No",
                        "Yes" if eod else "No",
                        final
                    ])

                else:
                    # ❌ No data → ABSENT
                    ws.append([date_str, "No", "No", "ABSENT"])

                current_date += timedelta(days=1)

        # 🔹 Save file
        safe_name = name.replace(" ", "_")
        file_name = f"{safe_name}_Attendance_Report.xlsx"

        wb.save(file_name)

        print(f"✅ Generated: {file_name}")


if __name__ == "__main__":
    generate_employee_reports()