import os
from slack_sdk import WebClient
from dotenv import load_dotenv
from datetime import datetime
from collections import defaultdict
from task import ai_detect_status
from storage import save_attendance

import json
import re

# Load env variables
load_dotenv()

# Ensure Groq key is available
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))

CHANNEL_ID = "C09NSRCQZFG"


# 🔹 Parse AI response safely
def parse_ai_response(ai_result):
    try:
        result_str = str(ai_result)
        cleaned = re.sub(r"```json|```", "", result_str).strip()
        return json.loads(cleaned)
    except Exception as e:
        print("Parsing Error:", e)
        return {"todo": False, "eod": False}


# 🔹 Fetch ALL messages using pagination (IMPORTANT)
def fetch_all_messages():
    messages = []
    cursor = None

    while True:
        response = client.conversations_history(
            channel=CHANNEL_ID,
            limit=100,
            cursor=cursor
        )

        messages.extend(response["messages"])

        cursor = response.get("response_metadata", {}).get("next_cursor")

        if not cursor:
            break

    return messages


# 🔹 Main attendance logic
def fetch_messages():
    try:
        messages = fetch_all_messages()

        today = datetime.now().date()

        # name → date → status
        attendance = defaultdict(lambda: defaultdict(lambda: {"todo": False, "eod": False}))

        for msg in messages:
            user_id = msg.get("user")
            text = msg.get("text", "")
            ts = msg.get("ts")

            if not user_id:
                continue

            msg_date = get_message_date(ts)

            # ✅ Filter only current month
            if msg_date.month != today.month or msg_date.year != today.year:
                continue

            name = get_user_name(user_id)

            text_lower = text.lower()

            # 🚀 Rule-based detection
            todo = "todo" in text_lower
            eod = "eod" in text_lower

            # 🤖 AI fallback
            if not todo and not eod:
                ai_result = ai_detect_status(text)
                print("AI RAW:", ai_result)

                parsed = parse_ai_response(ai_result)

                todo = parsed.get("todo", False)
                eod = parsed.get("eod", False)

            date_str = str(msg_date)

            if todo:
                attendance[name][date_str]["todo"] = True

            if eod:
                attendance[name][date_str]["eod"] = True

        # ✅ Save data
        save_attendance(attendance)

        print("\n📊 Attendance:\n")

        # ✅ Correct print for nested structure
        for name, dates in attendance.items():
            print(f"\n{name}:")

            for date, status in sorted(dates.items()):
                final_status = "PRESENT" if status["todo"] and status["eod"] else "ABSENT"

                print(f"{date} → TODO: {status['todo']} | EOD: {status['eod']} | {final_status}")

    except Exception as e:
        print("Error:", e)


# 🔹 Get user real name
def get_user_name(user_id):
    try:
        response = client.users_info(user=user_id)
        return response["user"]["real_name"]
    except:
        return user_id


# 🔹 Convert timestamp to date
def get_message_date(ts):
    return datetime.fromtimestamp(float(ts)).date()


if __name__ == "__main__":
    fetch_messages()