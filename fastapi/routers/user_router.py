from fastapi import APIRouter
from models.postgres_models import fetch_users

router = APIRouter()

@router.get("/")
async def get_users():
    return fetch_users()
