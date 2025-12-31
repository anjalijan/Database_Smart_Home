from fastapi import APIRouter, Request , HTTPException
from utils import execute_query, raise_not_found_error
from fastapi import HTTPException
from postgres.schemas.appliances import ApplianceCreate, ApplianceResponse,ApplianceDelete
from postgres.models.appliances import CREATE_APPLIANCE_QUERY, GET_APPLIANCE_BY_ID_QUERY,DELETE_APPLIANCE_QUERY,RESET_SEQUENCE_QUERY
#from database import get_db_connection

router = APIRouter()

# GET by appliacne id
@router.get("/appliances/{appliance_id}", response_model=ApplianceResponse)
async def get_appliance(appliance_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            GET_APPLIANCE_BY_ID_QUERY,
            params=(appliance_id,),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Appliance not found")
        return ApplianceResponse(**result)

# POST
@router.post("/appliances/", response_model=ApplianceResponse)
async def create_appliance(appliance: ApplianceCreate, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(  
            conn,
            CREATE_APPLIANCE_QUERY,
            params=(appliance.name, appliance.houseid),
            fetch_one=True,
            as_dict=True,
        )
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create appliance")
        return ApplianceResponse(**result)

# DELETE  
@router.delete("/appliances/{appliance_id}", response_model=ApplianceDelete)
async def delete_appliance(appliance_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            DELETE_APPLIANCE_QUERY,
            params=(appliance_id,), 
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Appliance not found or already deleted")
        await execute_query(
            conn,
            RESET_SEQUENCE_QUERY  
        )
        return ApplianceResponse(**result)
       
        
        
