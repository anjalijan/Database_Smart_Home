import schedule
import time
from datetime import datetime
from pymongo import MongoClient
from utils.email_utils import send_email
from models.postgres_models import fetch_users, fetch_houses
from templates.document_templates import (
    generate_advertisements,
    generate_weather,
    generate_government_letters,
    generate_utility_bills,
)
from utils.encryption import encrypt

mongo_client = MongoClient("mongodb://mongodb_notifications:27017/")
mongo_db = mongo_client["government_notifications"]

def send_periodic_notifications():
    """
    Sends periodic notifications (ads, weather, utility bills, government letters).
    """
    users = fetch_users()
    houses = fetch_houses()

    if not users or not houses:
        print("No users or houses found. Skipping notification schedule.")
        return

    # Send advertisements
    ads = generate_advertisements()
    for user in users:
        for ad in ads:
            send_email(user["email"], "Advertisement", ad)
            mongo_db.notifications.insert_one({
                "user_id": user["userid"],
                "type": "advertisement",
                "content": encrypt(ad),
                "timestamp": datetime.utcnow(),
            })

    # Send weather reports
    weather_reports = generate_weather(houses)
    for report in weather_reports:
        for user in users:
            send_email(user["email"], "Weather Report", report)
            mongo_db.notifications.insert_one({
                "user_id": user["userid"],
                "type": "weather",
                "content": encrypt(report),
                "timestamp": datetime.utcnow(),
            })

    print(f"Notifications sent at {datetime.now()}")

# Schedule notifications
schedule.every().day.at("09:00").do(send_periodic_notifications)

if __name__ == "__main__":
    print("Notification scheduler started.")
    while True:
        schedule.run_pending()
        time.sleep(1)