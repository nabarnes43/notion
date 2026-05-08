import requests
import json
import os
import sys
from dotenv import load_dotenv

load_dotenv()

NOTION_TOKEN = os.getenv("NOTION_TOKEN")

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

def delete_all(log_file):
    if not os.path.exists(log_file):
        print(f"❌ Log file not found: {log_file}")
        return

    with open(log_file, "r") as f:
        data = json.load(f)

    pages = data["pages_created"]

    if not pages:
        print("Log is empty — nothing to delete.")
        return

    print(f"🗑️  Deleting {len(pages)} pages from: {log_file}")
    deleted = 0

    for page in pages:
        response = requests.patch(
            f"https://api.notion.com/v1/pages/{page['id']}",
            headers=HEADERS,
            json={"archived": True}
        )
        if response.status_code == 200:
            print(f"  ✅ Deleted: {page['task']} — {page['date']}")
            deleted += 1
        else:
            print(f"  ❌ Failed: {page['task']}: {response.text}")

    os.remove(log_file)
    print(f"\n✅ Deleted {deleted} pages and removed log file.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python delete.py <path_to_log_file>")
        print("Example: python delete.py run_logs/run_2026-04-20_08-00-00.json")
        sys.exit(1)

    delete_all(sys.argv[1])