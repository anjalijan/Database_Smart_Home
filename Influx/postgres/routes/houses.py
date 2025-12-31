from fastapi import APIRouter, HTTPException, Request
from utils import execute_query  # Assuming execute_query is a utility function for executing SQL queries
from postgres.schemas.houses import HouseCreate, HouseResponse, HouseDelete
from postgres.models.houses import CREATE_HOUSE_QUERY, GET_HOUSE_BY_ID_QUERY, DELETE_HOUSE_QUERY, RESET_SEQUENCE_QUERY

router = APIRouter()

# GET 
@router.get("/houses/{house_id}", response_model=HouseResponse)
async def get_house_by_id(house_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            GET_HOUSE_BY_ID_QUERY,
            params=(house_id,),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="House not found")
        return HouseResponse(**result)

# POST 
@router.post("/houses/", response_model=HouseResponse)
async def create_house(house: HouseCreate, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            CREATE_HOUSE_QUERY,
            params=(house.addressline1, house.addressline2, house.city),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create house")
        return HouseResponse(**result)

# DELETE 
@router.delete("/houses/{house_id}", response_model=HouseDelete)
async def delete_house(house_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        # Delete house by house_id
        result = await execute_query(
            conn,
            DELETE_HOUSE_QUERY,
            params=(house_id,),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="House not found or already deleted")
        await execute_query(
            conn,
            RESET_SEQUENCE_QUERY
        )
        return HouseResponse(**result)
