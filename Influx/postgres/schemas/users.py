from pydantic import BaseModel
from typing import Optional

# Shared Base Schemas
class UserBase(BaseModel):
    firstname: str
    lastname: str
    email: str


# Schema for Creation (POST)
class UserCreate(UserBase):
    pass

# Schema for Reading (GET)
class UserResponse(UserBase):
    userid: int

    class Config:
        from_attributes = True 


# Schema for Update (PUT/PATCH)
class UserUpdate(BaseModel):
    firstname: Optional[str] = None
    lastname: Optional[str] = None
    email: Optional[str] = None 

# Schema for Deletion (DELETE)
class UserDelete(BaseModel):
    userid: int

