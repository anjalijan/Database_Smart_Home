from pydantic import BaseModel
from typing import Optional

# Shared Base Schemas
class SensorBase(BaseModel):
    name: str
    metadata: str
    applianceid: int

# Schema for Creation (POST)
class SensorCreate(SensorBase):
    pass

# Schema for Reading (GET)
class SensorResponse(SensorBase):
    sensorid: int

    class Config:
        from_attributes = True

# Schema for Update (PUT/PATCH)
class SensorUpdate(BaseModel):
    name: Optional[str] = None
    metadata: Optional[str] = None
    applianceid: Optional[int] = None

# Schema for Deletion (DELETE)
class SensorDelete(BaseModel):
    sensorid: int

