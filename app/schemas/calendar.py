from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: str
    password_hash: str

class HouseCreate(BaseModel):
    address: str
    housename: str
    city: str

class ResidentCreate(BaseModel):
    house_id: int
    user_id: int
    usertype: str
    start_date: str
    end_date: Optional[str] = None

class CalendarCreate(BaseModel):
    house_id: int
    user_id: int
    title: str
    description: Optional[str] = None

class CalendarEntryCreate(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    is_recurring: bool = False
    recurrence_pattern: Optional[str] = None
