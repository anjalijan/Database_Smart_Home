from fastapi import APIRouter, Request , HTTPException
from utils import execute_query, raise_not_found_error
from fastapi import HTTPException
from postgres.schemas.sensors import SensorCreate, SensorResponse,SensorUpdate, SensorDelete
from postgres.models.sensors import CREATE_SENSOR_QUERY, GET_SENSOR_BY_ID_QUERY,UPDATE_SENSOR_BY_ID_QUERY,DELETE_SENSOR_QUERY,RESET_SEQUENCE_QUERY

router = APIRouter()

# GET by sensor id
@router.get("/sensors/{sensor_id}", response_model=SensorResponse)
async def get_sensor(sensor_id: int,request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            GET_SENSOR_BY_ID_QUERY,
            params=(sensor_id,),
            fetch_one=True,
            as_dict=True
        )
    if not result:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return SensorResponse(**result)

# POST
@router.post("/sensors/", response_model=SensorResponse)
async def create_sensor(sensors: SensorCreate,request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            CREATE_SENSOR_QUERY,
            params=(sensors.name, sensors.metadata, sensors.applianceid),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create sensor")
        return SensorResponse(**result)
#PATCH 
@router.patch("/sensors/{sensor_id}", response_model=SensorResponse)
async def update_sensor(sensor_id: int, sensor: SensorUpdate, request: Request):
    # Construct the set clause for updating only provided fields
    update_fields = []
    params = []
    
    if sensor.name:
        update_fields.append("name = %s")
        params.append(sensor.name)
    if sensor.metadata:
        update_fields.append("metadata = %s")
        params.append(sensor.metadata)
    if sensor.applianceid:
        update_fields.append("applianceid = %s")
        params.append(sensor.applianceid)
    if not update_fields:
        raise HTTPException(status_code=400, detail="No valid fields provided to update")
    
    set_clause = ", ".join(update_fields)
    update_query = UPDATE_SENSOR_BY_ID_QUERY.format(set_clause=set_clause)
    params.append(sensor_id)

    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            update_query,
            params=tuple(params),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Sensor not found")
        return SensorResponse(**result)
# DELETE
@router.delete("/sensors/{sensor_id}", response_model=SensorDelete)
async def delete_sensor(sensor_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            DELETE_SENSOR_QUERY,
            params=(sensor_id,), 
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Sensor not found or already deleted")
        await execute_query(
            conn,
            RESET_SEQUENCE_QUERY  
        )
        return SensorResponse(**result)
