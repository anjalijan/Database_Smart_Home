from fastapi import APIRouter, Request, HTTPException
from utils import execute_query  # Assuming execute_query is a helper to run queries
from postgres.schemas.users import UserCreate, UserResponse, UserDelete
from postgres.models.users import CREATE_USER_QUERY, GET_USER_BY_ID_QUERY, DELETE_USER_QUERY,RESET_SEQUENCE_QUERY

router = APIRouter()

# GET by user ID
@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            GET_USER_BY_ID_QUERY,
            params=(user_id,),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse(**result)

# POST to create a new user
@router.post("/users/", response_model=UserResponse)
async def create_user(user: UserCreate, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            CREATE_USER_QUERY,
            params=(user.firstname, user.lastname, user.email),
            fetch_one=True,
            as_dict=True,
        )
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create user")
        return UserResponse(**result)

# DELETE by user ID
@router.delete("/users/{user_id}", response_model=UserDelete)
async def delete_user(user_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            DELETE_USER_QUERY,
            params=(user_id,),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Subscription not found or already deleted")
        await execute_query(
            conn,
            RESET_SEQUENCE_QUERY  
        )
        return UserResponse(**result)