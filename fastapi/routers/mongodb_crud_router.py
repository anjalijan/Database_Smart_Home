from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

router = APIRouter()

# MongoDB connection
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

# Pydantic model for input validation
class Notification(BaseModel):
    user_id: int
    type: str
    content: str = Field(..., example="Notification message content")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

@router.get("/")
async def get_all_notifications():
    """
    Get all notifications from MongoDB.
    """
    notifications = list(mongo_db.notifications.find())
    if not notifications:
        raise HTTPException(status_code=404, detail="No notifications found.")
    return [serialize_mongo_record(notification) for notification in notifications]

@router.get("/{notification_id}")
async def get_notification(notification_id: str):
    """
    Get a specific notification by ID.
    """
    try:
        notification = mongo_db.notifications.find_one({"_id": ObjectId(notification_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid notification ID format.")
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found.")
    return serialize_mongo_record(notification)

@router.post("/")
async def create_notification(notification: Notification):
    """
    Create a new notification in MongoDB.
    """
    notification_data = notification.dict()
    inserted_id = mongo_db.notifications.insert_one(notification_data).inserted_id
    return {"message": "Notification created", "notification_id": str(inserted_id)}

@router.put("/{notification_id}")
async def update_notification(notification_id: str, updated_notification: Notification):
    """
    Update an existing notification in MongoDB.
    """
    try:
        result = mongo_db.notifications.update_one(
            {"_id": ObjectId(notification_id)},
            {"$set": updated_notification.dict()}
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid notification ID format.")
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found.")
    return {"message": "Notification updated successfully."}

@router.delete("/{notification_id}")
async def delete_notification(notification_id: str):
    """
    Delete a notification by ID.
    """
    try:
        result = mongo_db.notifications.delete_one({"_id": ObjectId(notification_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid notification ID format.")
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found.")
    return {"message": "Notification deleted successfully."}


@router.delete("/notifications/")
async def delete_all_notifications():
    """
    Delete all notifications from MongoDB.
    """
    try:
        result = mongo_db.notifications.delete_many({})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="No notifications found to delete.")
        return {"message": f"All notifications deleted successfully. Total deleted: {result.deleted_count}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete notifications. Error: {str(e)}")

