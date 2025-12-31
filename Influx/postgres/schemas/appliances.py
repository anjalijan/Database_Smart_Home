from pydantic import BaseModel
from typing import Optional

# Shared Base Schemas
class ApplianceBase(BaseModel):
    name: str
    houseid: int

# Schema for Creation (POST)
class ApplianceCreate(ApplianceBase):
    pass

# Schema for Reading (GET)
class ApplianceResponse(ApplianceBase):
    applianceid: int

    class Config:
        from_attributes = True 

# Schema for Update (PUT/PATCH)
class ApplianceUpdate(BaseModel):
    name: Optional[str] = None
    houseid: Optional[int] = None

# Schema for Deletion (DELETE)
class ApplianceDelete(BaseModel):
    applianceid: int



