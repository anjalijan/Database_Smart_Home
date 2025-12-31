from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from models.postgres_models import fetch_users, fetch_houses, fetch_house_user_relationship, user_exists
from templates.document_templates import (
    generate_advertisements,
    generate_weather,
    generate_government_letters,
    generate_utility_bills,
)
from utils.encryption import encrypt
from utils.email_utils import send_email
from pymongo import MongoClient
from datetime import datetime

router = APIRouter()

mongo_client = MongoClient("mongodb://mongodb_notifications:27017/")
mongo_db = mongo_client["government_notifications"]

# Helper function to serialize MongoDB records
def serialize_mongo_record(record):
    """
    Converts a MongoDB record (dict) into a JSON-serializable format.
    - Converts ObjectId to string.
    """
    if not record:
        return None
    if "_id" in record:
        record["_id"] = str(record["_id"])
    return record

# Define a Pydantic model for the request body
class NotificationRequest(BaseModel):
    user_id: int = None
    house_id: int = None
    notification_type: str


@router.post("/send_notification/")
async def send_notification(request: NotificationRequest):
    """
    Send a specific type of notification to a user or house and log the full message in MongoDB.
    """
    if request.notification_type == "utility":
        # Validate house_id for utility notifications
        if not request.house_id:
            raise HTTPException(status_code=400, detail="House ID is required for utility notifications.")
        houses = fetch_houses()
        house = next((h for h in houses if h["houseid"] == request.house_id), None)
        if not house:
            raise HTTPException(status_code=404, detail=f"House with ID {request.house_id} not found.")
        # Generate utility bill content
        utility_bills = generate_utility_bills(houses)
        content = utility_bills.get(request.house_id, "No utility bill found for this house.")

        # Fetch users in the house
        house_users = fetch_house_user_relationship()
        users_in_house = [user for user in house_users if user["houseid"] == request.house_id]
        if not users_in_house:
            raise HTTPException(status_code=404, detail=f"No users found for house ID {request.house_id}.")

        # Send utility notifications
        for user in users_in_house:
            subject = "Utility Bill Notification"
            email_content = content.format(
                first_name=user["firstname"],
                last_name=user["lastname"],
            )
            send_email(user["email"], subject, email_content)
            mongo_db.notifications.insert_one({
                "user_id": user["userid"],
                "house_id": request.house_id,
                "email": user["email"],
                "type": "utility",
                "subject": subject,
                "content": encrypt(email_content),
                "timestamp": datetime.utcnow()
            })
        return {"message": f"Utility bill notifications sent to house ID {request.house_id}."}
    else:
        # Validate user_id for other notifications
        if not request.user_id:
            raise HTTPException(status_code=400, detail="User ID is required for this type of notification.")
        if not user_exists(request.user_id):
            raise HTTPException(status_code=404, detail=f"User with ID {request.user_id} does not exist.")

        # Generate notification content
        if request.notification_type == "advertisement":
            content = generate_advertisements()[0]
        elif request.notification_type == "weather":
            houses = fetch_houses()
            content = generate_weather(houses)[0]
        elif request.notification_type == "government":
            houses = fetch_houses()
            content = list(generate_government_letters(houses).values())[0]
        else:
            raise HTTPException(status_code=400, detail="Invalid notification type.")

        # Fetch user data
        users = fetch_users()
        user = next((u for u in users if u["userid"] == request.user_id), None)
        if not user:
            raise HTTPException(status_code=404, detail=f"User with ID {request.user_id} not found in PostgreSQL.")

        # Send the notification
        subject = f"{request.notification_type.capitalize()} Notification"
        email_content = content.format(
            first_name=user["firstname"],
            last_name=user["lastname"]
        )
        send_email(user["email"], subject, email_content)

        # Log the notification in MongoDB
        mongo_db.notifications.insert_one({
            "user_id": user["userid"],
            "email": user["email"],
            "type": request.notification_type,
            "subject": subject,
            "content": encrypt(email_content),
            "timestamp": datetime.utcnow()
        })
        return {"message": f"{request.notification_type.capitalize()} notification sent to user ID {request.user_id}."}

@router.post("/send_notifications/")
async def send_notifications():
    """
    Send all types of notifications to all users and log full messages in MongoDB.
    """
    users = fetch_users()
    houses = fetch_houses()
    house_users = fetch_house_user_relationship()

    if not users or not houses or not house_users:
        raise HTTPException(status_code=404, detail="No data found in the database.")

    # Map users to houses using house_users relationship
    for user in users:
        house_relation = next((rel for rel in house_users if rel["userid"] == user["userid"]), None)
        user["houseid"] = house_relation["houseid"] if house_relation else None

    # Advertisement notifications
    ads = generate_advertisements(users, houses)
    for user, ad in zip(users, ads):
        subject = "Advertisement Notification"
        email_content = ad
        send_email(user["email"], subject, email_content)
        mongo_db.notifications.insert_one({
            "user_id": user["userid"],
            "email": user["email"],
            "type": "advertisement",
            "subject": subject,
            "content": encrypt(email_content),
            "timestamp": datetime.utcnow()
        })

    # Utility bill notifications (by houseid)
    utility_bills = generate_utility_bills(houses, users)
    current_date = datetime.now().strftime("%Y-%m-%d")  
    for user_id, bill in utility_bills.items():
        # Find user details by user_id
        user = next((u for u in users if u["userid"] == user_id), None)
        
        if user:
            house_id = user["houseid"]
            email_content = bill
            subject = f"Utility Bill Notification for {current_date}"
            
            # Send email notification
            send_email(user["email"], subject, email_content)
            
            # Insert notification into MongoDB
            mongo_db.notifications.insert_one({
                "user_id": user_id,
                "house_id": house_id,
                "email": user["email"],
                "type": "utility",
                "subject": subject,
                "content": encrypt(email_content),  # Assuming encrypt is a function for encrypting content
                "timestamp": datetime.utcnow(),
            })
    
    return {"message": "Notifications sent successfully."}