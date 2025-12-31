from pydantic import BaseModel
from typing import Optional

# Shared Base Schemas
class SubscriptionBase(BaseModel):
    interval: int
    thresholdlower: Optional[int] = None  # Lower threshold (optional)
    thresholdupper: Optional[int] = None  # Upper threshold (optional)
    sensorid: int
    userid: int


# Schema for Creation (POST)
class SubscriptionCreate(SubscriptionBase):
    pass

# Schema for Reading (GET)
class SubscriptionResponse(SubscriptionBase):
    subscriptionid: int

    class Config:
        from_attributes = True 

# Schema for Update (PUT/PATCH)
class SubscriptionUpdate(BaseModel):
    interval: Optional[int] = None
    thresholdlower: Optional[int] = None
    thresholdupper: Optional[int] = None
    sensorid: Optional[int] = None
    userid: Optional[int] = None  #needed because of the foreign key relation

# Schema for Deletion (DELETE)
class SubscriptionDelete(BaseModel):
    subscriptionid: int
