import requests
import json
import os
import time
from datetime import datetime, timedelta, date
from dotenv import load_dotenv

load_dotenv()


def notion_request(method, url, headers, json=None, retries=3, timeout=30):
    for attempt in range(retries):
        try:
            resp = requests.request(method, url, headers=headers, json=json, timeout=timeout)
            return resp
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            if attempt < retries - 1:
                wait = 2 ** attempt
                print(f"  ⚠️  Notion API timeout, retrying in {wait}s... ({attempt+1}/{retries})")
                time.sleep(wait)
            else:
                raise

# ─────────────────────────────────────────────
# LOG SETUP
# ─────────────────────────────────────────────
LOG_DIR = "run_logs"
os.makedirs(LOG_DIR, exist_ok=True)

run_timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
LOG_FILE = os.path.join(LOG_DIR, f"run_{run_timestamp}.json")

run_log = {
    "run_timestamp": run_timestamp,
    "week": None,
    "pages_created": []
}

def save_to_log(page_id, task_name, task_date):
    run_log["pages_created"].append({
        "id": page_id,
        "task": task_name,
        "date": str(task_date),
        "created_at": str(datetime.now())
    })
    with open(LOG_FILE, "w") as f:
        json.dump(run_log, f, indent=2)

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
TASKS_DB_ID = "b4502252-dbfc-4a0e-8f38-456f8b0b6878"
TRACKER_DB_ID = "32677694-506b-8042-94fb-e5ffd5aace75"
ASSIGNEE_ID = "f6000799-887a-4344-8d29-2b8bd45ececd"

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

# ─────────────────────────────────────────────
# DATE SETUP
# ─────────────────────────────────────────────
today = datetime.now().date()
this_monday = today - timedelta(days=today.weekday())
last_monday = this_monday - timedelta(days=7)
last_sunday = this_monday - timedelta(days=1)

this_week_title = f"{this_monday.strftime('%B %-d, %Y')}"
last_week_title = f"{last_monday.strftime('%B %-d, %Y')}"

run_log["week"] = str(this_monday)


print(f"📅 This week: {this_monday} → {this_monday + timedelta(days=6)}")
print(f"📅 Last week: {last_monday} → {last_sunday}")

# ─────────────────────────────────────────────
# DAILY TASKS CONFIG
# ─────────────────────────────────────────────
DAILY_TASKS = [
    {   # 1. Workout/Stretch — Mon–Thu
        "days": [0, 1, 2, 3],
        "template_id": "2a077694-506b-80fb-85c2-f8bcd8dbdd07",
        "properties": {
            "Task name": "Workout/Stretch",
            "Category": "Miscellaneous",
            "Estimated Minutes": 120,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29f77694506b80ed8110de176c9e80aa"],
        }
    },
    {   # 2. Journal — every day
        "days": [0, 1, 2, 3, 4, 5, 6],
        "template_id": "2b877694-506b-801c-9a1a-f5dcb4cf5e7e",
        "properties": {
            "Task name": "Journal",
            "Category": "Miscellaneous",
            "Estimated Minutes": 10,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 3. Make Checking Total 500 + Pay Credit Cards — every Monday
        "days": [0],
        "template_id": "31ffe0f9-5fe9-4d80-93e2-0bac2f0e88dc",
        "properties": {
            "Task name": "Make Checking Total 500 + Pay Credit Cards",
            "Flags": ["Time Sensitive"],
            "Estimated Minutes": 30,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/2a077694506b80a191f2cee8b5f19eb3"],
        }
    },
    {   # 4. Do Full Finances — first Monday of month
        "days": [0],
        "template_id": "652de69d-1401-44fd-8da2-b2ecce0864da",
        "condition": "first_monday_of_month",
        "properties": {
            "Task name": "Do Full Finances",
            "Estimated Minutes": 30,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/2a077694506b80a191f2cee8b5f19eb3"],
        }
    },
    {   # 5. Journal Reset — last Monday of month (review this month, plan next month)
        "days": [0],
        "template_id": "33b77694-506b-80d7-82bc-ea8d1ad430a5",
        "condition": "last_monday_of_month",
        "properties": {
            "Task name": "Journal Reset",
            "Estimated Minutes": 45,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 6. Backup Data — first Monday of month
        "days": [0],
        "template_id": "17e77694-506b-804d-a74c-c6f27c768661",
        "condition": "first_monday_of_month",
        "properties": {
            "Task name": "Backup Data",
            "Estimated Minutes": 30,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 7. Weekly Backlog And Task Cleaning — every Monday
        "days": [0],
        "template_id": "ed52ad06-278d-4808-8f94-55ee3ca20203",
        "properties": {
            "Task name": "Weekly Backlog And Task Cleaning",
            "Category": "Miscellaneous",
            "Estimated Minutes": 30,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 8. Meal Prep Full Week — Saturday
        "days": [5],
        "template_id": "30177694-506b-8063-9c2f-e56a393d877e",
        "properties": {
            "Task name": "Meal Prep Full Week",
            "Estimated Minutes": 180,
            "Category": "Miscellaneous",
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 9. Laundry — Saturday
        "days": [5],
        "template_id": "30177694-506b-804e-a9c7-cc6c714798f1",
        "properties": {
            "Task name": "Laundry",
            "Category": "Miscellaneous",
            "Estimated Minutes": 60,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 10. Hair Refresh — Saturday
        "days": [5],
        "template_id": "30177694-506b-8017-bb2c-cf4ada5f9211",
        "properties": {
            "Task name": "Hair Refresh",
            "Estimated Minutes": 180,
            "Category": "Miscellaneous",
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/2f377694506b80eeba2bd5485e3ca466"],
        }
    },
    {   # 11. Grocery Shopping — Saturday
        "days": [5],
        "template_id": "30177694-506b-80c3-ad7d-d92d0ed9b7aa",
        "properties": {
            "Task name": "Grocery Shopping",
            "Estimated Minutes": 120,
            "Category": "Miscellaneous",
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 12. Plan Day Objectives — every day
        "days": [1, 2, 3, 4, 5, 6],
        "template_id": "19277694-506b-8011-aac1-c39d13e10ff4",
        "properties": {
            "Task name": "Plan Day Objectives",
            "Category": "Miscellaneous",
            "Estimated Minutes": 10,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    # {   # 13. Real Estate Work — Mon–Fri
    #     "days": [0, 1, 2, 3, 4],
    #     "template_id": "28577694-506b-806f-9745-e64ab418e673",
    #     "properties": {
    #         "Task name": "Real Estate Work",
    #         "Category": "Miscellaneous",
    #         "Estimated Minutes": 10,
    #         "Status": "Not Started",
    #         "Projects": ["https://www.notion.so/27d77694506b80fc8b16df7206bb3bdd"],
    #     }
    # },
    {   # 14. Mastercard Job — Mon–Fri
        "days": [0, 1, 2, 3, 4],
        "template_id": "2f177694-506b-80c5-ae1a-de9e2acad90f",
        "properties": {
            "Task name": "Mastercard Job",
            "Estimated Minutes": 480,
            "Category": "Miscellaneous",
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/1ec77694506b80db965fd96958b46041"],
        }
    },
    {   # 15. Replace Toothbrush Head — once every 3 months, first Monday
        "days": [0],
        "template_id": "2d677694-506b-80fb-8492-c719717a4cfc",
        "condition": "every_3_months_first_monday",
        "properties": {
            "Task name": "Replace Toothbrush Head",
            "Estimated Minutes": 10,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 16. Reset Google Takeout Archive — yearly, Monday after March 15, starting 2027
        "days": [0],
        "template_id": "32577694-506b-8026-9775-fd84562daf53",
        "condition": "monday_after_march15_from_2027",
        "properties": {
            "Task name": "Reset Google Takeout Archive",
            "Estimated Minutes": 10,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 17. Fund Roth 2026 — first Monday after Aug 1, starting 2027
        "days": [0],
        "template_id": "32777694-506b-800b-ba50-df2d42385cd8",
        "condition": "first_monday_after_aug1_from_2027",
        "properties": {
            "Task name": "Fund Roth 2026",
            "Estimated Minutes": 30,
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/29977694506b80e0871ef367f2d6c0cd"],
        }
    },
    {   # 18. CRM List Calls + Texts — Saturday
        "days": [5],
        "template_id": "2a477694-506b-8018-b2c1-d36af86f2b43",
        "properties": {
            "Task name": "CRM List Calls + Texts",
            "Estimated Minutes": 30,
            "Category": "Miscellaneous",
            "Status": "Not Started",
            "Projects": ["https://www.notion.so/34f77694506b80baa877e0820bc06297"],
        }
    },
]
# ─────────────────────────────────────────────
# CONDITION HELPERS
# ─────────────────────────────────────────────
def check_condition(condition_name, task_date):
    if condition_name == "first_monday_of_month":
        return task_date.weekday() == 0 and task_date.day <= 7

    if condition_name == "last_monday_of_month":
        return task_date.weekday() == 0 and (task_date + timedelta(days=7)).month != task_date.month

    if condition_name == "every_3_months_first_monday":
        if not (task_date.weekday() == 0 and task_date.day <= 7):
            return False
        start = date(2025, 1, 6)
        months_diff = (task_date.year - start.year) * 12 + (task_date.month - start.month)
        return months_diff % 3 == 0

    if condition_name == "monday_after_march15_from_2027":
        if task_date.year < 2027 or task_date.weekday() != 0:
            return False
        target = date(task_date.year, 3, 15)
        days_ahead = (7 - target.weekday()) % 7 or 7
        return task_date == target + timedelta(days=days_ahead)

    if condition_name == "first_monday_after_aug1_from_2027":
        if task_date.year < 2027 or task_date.weekday() != 0:
            return False
        target = date(task_date.year, 8, 1)
        days_ahead = (7 - target.weekday()) % 7 or 7
        return task_date == target + timedelta(days=days_ahead)

    return True

# ─────────────────────────────────────────────
# STEP 1: CREATE THIS WEEK'S TASKS
# ─────────────────────────────────────────────
def create_daily_tasks():
    print("\n📋 Creating daily tasks for this week...")
    created = 0
    total_estimated = 0

    for task_config in DAILY_TASKS:
        days = task_config["days"]
        condition = task_config.get("condition")
        props = task_config["properties"]

        for day_offset in days:
            task_date = this_monday + timedelta(days=day_offset)

            if task_date < today:
                continue
            if condition and not check_condition(condition, task_date):
                continue

            notion_props = {
                "Task name": {"title": [{"text": {"content": props["Task name"]}}]},
                "Status": {"status": {"name": props.get("Status", "Not Started")}},
                "Date Visbible ": {"date": {"start": str(task_date)}},
                "Assignee": {"people": [{"id": ASSIGNEE_ID}]},
            }
            if "Category" in props:
                notion_props["Category"] = {"select": {"name": props["Category"]}}
            if "Estimated Minutes" in props:
                notion_props["Estimated Minutes"] = {"number": props["Estimated Minutes"]}
                total_estimated += props["Estimated Minutes"]
            if "Flags" in props:
                notion_props["Flags"] = {"multi_select": [{"name": f} for f in props["Flags"]]}
            if "Projects" in props:
                notion_props["Projects"] = {
                    "relation": [{"id": url.split("/")[-1]} for url in props["Projects"]]
                }

            response = notion_request(
                "POST", "https://api.notion.com/v1/pages",
                headers=HEADERS,
                json={"parent": {"database_id": TASKS_DB_ID}, "properties": notion_props}
            ).json()

            new_page_id = response.get("id")
            if not new_page_id:
                print(f"  ❌ Failed: {props['Task name']} on {task_date}: {response.get('message')}")
                continue

            template_id = task_config.get("template_id")
            if template_id:
                notion_request(
                    "POST", f"https://api.notion.com/v1/pages/{new_page_id}/apply_template",
                    headers=HEADERS,
                    json={"template_id": template_id})

            if "checklist" in props:
                children = [
                    {"object": "block", "type": "to_do", "to_do": {
                        "rich_text": [{"text": {"content": item}}], "checked": False
                    }}
                    for item in props["checklist"]
                ]
                notion_request(
                    "PATCH", f"https://api.notion.com/v1/blocks/{new_page_id}/children",
                    headers=HEADERS,
                    json={"children": children}
                )

            print(f"  ✅ {task_date.strftime('%A %b %-d')} — {props['Task name']}")
            save_to_log(new_page_id, props['Task name'], task_date)
            created += 1

    print(f"\n✅ Created {created} tasks | Estimated this week: {total_estimated} mins ({round(total_estimated/60, 1)} hrs)")
    return total_estimated

# ─────────────────────────────────────────────
# STEP 2: CREATE THIS WEEK'S TRACKER ROW
# ─────────────────────────────────────────────
def create_this_week_tracker_row(total_estimated):
    print(f"\n📝 Creating tracker row: {this_week_title}")

    response = notion_request(
        "POST", "https://api.notion.com/v1/pages",
        headers=HEADERS,
        json={
            "parent": {"database_id": TRACKER_DB_ID},
            "properties": {
                "Title": {"title": [{"text": {"content": this_week_title}}]},
                "Estimate Start Of Week": {"number": total_estimated},
            }
        }
    )

    if response.status_code == 200:
        tracker_id = response.json().get("id")
        save_to_log(tracker_id, "Weekly Tracker Row", this_monday)
        print(f"  ✅ Created: {this_week_title} — {total_estimated} mins estimated")
    else:
        print(f"  ❌ Failed: {response.text}")

# ─────────────────────────────────────────────
# STEP 3: FIND LAST WEEK'S TRACKER ROW
# ─────────────────────────────────────────────
def find_last_week_tracker_row():
    print(f"\n🔍 Finding last week's tracker row: {last_week_title}")

    response = notion_request(
        "POST", f"https://api.notion.com/v1/databases/{TRACKER_DB_ID}/query",
        headers=HEADERS,
        json={"filter": {"property": "Title", "title": {"equals": last_week_title}}}
    ).json()

    results = response.get("results", [])
    if results:
        print(f"  ✅ Found by title")
        return results[0]["id"]

    # Fallback: most recently created row
    print(f"  ⚠️  Not found by title, falling back to most recent row...")
    response = notion_request(
        "POST", f"https://api.notion.com/v1/databases/{TRACKER_DB_ID}/query",
        headers=HEADERS,
        json={"sorts": [{"property": "Created time", "direction": "descending"}], "page_size": 2}
    ).json()

    results = response.get("results", [])
    # skip the row we just created this week, take the one before it
    if len(results) > 1:
        print(f"  ✅ Found by fallback")
        return results[1]["id"]
    elif results:
        return results[0]["id"]

    print(f"  ❌ Could not find last week's row")
    return None

# ─────────────────────────────────────────────
# STEP 4: PULL + SUM LAST WEEK'S COMPLETED TASKS
# ─────────────────────────────────────────────
def get_last_week_total_minutes():
    print(f"\n🔍 Fetching completed tasks from {last_monday} to {last_sunday}...")
    url = f"https://api.notion.com/v1/databases/{TASKS_DB_ID}/query"
    payload = {
        "filter": {"property": "Status", "status": {"equals": "Done"}}
    }

    all_tasks = []
    while True:
        response = notion_request("POST", url, headers=HEADERS, json=payload).json()
        all_tasks.extend(response.get("results", []))
        if not response.get("has_more"):
            break
        payload["start_cursor"] = response["next_cursor"]

    def get_daily_work_date(t):
        try:
            start = t["properties"]["Daily Work Created Time"]["formula"]["date"]["start"]
            return datetime.fromisoformat(start).date()
        except:
            return None

    all_tasks = [t for t in all_tasks if get_daily_work_date(t) and last_monday <= get_daily_work_date(t) <= last_sunday]

    total_minutes = sum(
        (t["properties"].get("Total Minutes", {}).get("rollup", {}).get("number") or 0)
        for t in all_tasks
    )

    print(f"  Found {len(all_tasks)} completed tasks — {total_minutes} mins logged")
    return total_minutes

# ─────────────────────────────────────────────
# STEP 5: UPDATE LAST WEEK'S TRACKER ROW
# ─────────────────────────────────────────────
def update_last_week_tracker_row(row_id, total_minutes_logged):
    response = notion_request(
        "PATCH", f"https://api.notion.com/v1/pages/{row_id}",
        headers=HEADERS,
        json={
            "properties": {
                "Total Minutes Logged": {"number": total_minutes_logged},
            }
        }
    )

    if response.status_code == 200:
        print(f"  ✅ Updated last week's row: {total_minutes_logged} mins logged")
    else:
        print(f"  ❌ Failed: {response.text}")

# ─────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────
total_estimated = create_daily_tasks()
create_this_week_tracker_row(total_estimated)
last_week_row_id = find_last_week_tracker_row()
if last_week_row_id:
    total_minutes_logged = get_last_week_total_minutes()
    update_last_week_tracker_row(last_week_row_id, total_minutes_logged)

print("\n🎉 Monday morning script complete!")