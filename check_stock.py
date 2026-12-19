
import os
import json
import requests
from datetime import datetime, timezone

API_URL = "https://www.gamersberg.com/api/blox-fruits/stock"
WEBHOOK = os.environ.get("DISCORD_WEBHOOK")
STATE_FILE = "stock-state.json"

def get_stock():
    response = requests.get(API_URL, timeout=20)
    response.raise_for_status()

    data = response.json()
    item = data["data"][0]

    return {
        "normalStock": item["normalStock"],
        "mirageStock": item["mirageStock"]
    }

def main():
    stock = get_stock()

    previous = None
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as file:
            previous = json.load(file).get("stock")

    if previous != stock and previous is not None:
        if not WEBHOOK:
            raise RuntimeError("DISCORD_WEBHOOK secret is missing")

        message = {
            "embeds": [{
                "title": "🌊 Blox Fruits Stock Changed!",
                "description": (
                    f"**Normal Stock:**\n{stock['normalStock']}\n\n"
                    f"**Mirage Stock:**\n{stock['mirageStock']}"
                ),
                "color": 3447003,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }

        result = requests.post(
            WEBHOOK,
            json=message,
            timeout=20
        )
        result.raise_for_status()
        print("Discord notification sent!")

    else:
        print("First run or no stock changes.")

    saved_data = {
        "stock": stock,
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }

    with open(STATE_FILE, "w") as file:
        json.dump(saved_data, file, indent=2)

if __name__ == "__main__":
    main()
