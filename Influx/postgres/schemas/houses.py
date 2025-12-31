from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# Shared Base Schemas
class HouseBase(BaseModel):
    addressline1: str
    addressline2: Optional[str] = None 
    city: str
    
# Schema for Creation (POST)
class HouseCreate(HouseBase):
    pass

# Schema for Reading (GET)
class HouseResponse(HouseBase):
    houseid: int
    class Config:
        from_attributes = True 

# Schema for Update (PUT/PATCH)
class HouseUpdate(HouseBase):
    addressline1: Optional[str] = None
    addressline2: Optional[str] = None
    city: Optional[str] = None

# Schema for Deletion (DELETE)
class HouseDelete(BaseModel):
    houseid: int

