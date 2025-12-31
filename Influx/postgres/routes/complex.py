from fastapi import APIRouter, Request, HTTPException
from utils import execute_query
from pydantic import BaseModel
from typing import Optional
from typing import List

router = APIRouter()
"""
Get the number of sensors in a specific house by house_id
"""


class SensorCountResponse(BaseModel):
    houseid: int
    sensor_count: int


# Function to get the sensor count for a given house - Model
async def get_sensors_count_for_house(conn, house_id: int):
    query = """
        SELECT h.houseid AS houseid, h.addressline1 AS addressline1, h.addressline2 AS addressline2, 
        h.city AS city, COUNT(s.sensorid) AS sensor_count
        FROM house h
        LEFT JOIN appliance a ON h.houseid= a.houseid 
        LEFT JOIN sensors s ON a.applianceid=s.applianceid
        WHERE h.houseid = %s
        GROUP BY h.houseid;
    """
    result = await execute_query(
        conn, query, params=(house_id,), fetch_one=True, as_dict=True
    )
    return result


# Route
@router.get("/houses/{house_id}/sensor_count", response_model=SensorCountResponse)
async def get_sensor_count(house_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await get_sensors_count_for_house(conn, house_id)
        if not result:
            raise HTTPException(status_code=404, detail="House not found")
        return result


"""
Get the subscribed sensors for a sepecific user with user_id

"""


class SensorResponse(BaseModel):
    userid: int
    sensorid: int
    name: str
    metadata: str


async def get_sensors_for_user(conn, user_id: int):
    query = """
        SELECT s.sensorid, sub.userid, s.name, s.metadata
        FROM sensors s
        JOIN subscriptions sub ON s.sensorid = sub.sensorid
        WHERE sub.userid = %s;
    """
    result = await execute_query(
        conn, query, params=(user_id,), fetch_all=True, as_dict=True
    )
    return result


@router.get("/users/{user_id}/sensors", response_model=List[SensorResponse])
async def get_sensors(user_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await get_sensors_for_user(conn, user_id)
        if not result:
            raise HTTPException(
                status_code=404, detail=f"No sensors found for user {user_id}"
            )
        return [SensorResponse(**sensor) for sensor in result]


