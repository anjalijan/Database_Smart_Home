from fastapi import APIRouter, Request
from loguru import logger
from influx.schemas import (
    InsertMeasurementRequest,
    InsertMeasurementResponse,
    ListResponse,
)
from utils import get_influx_client, handle_influx_operation
from datetime import datetime
router = APIRouter()
write_router = APIRouter(prefix="/write")
read_router = APIRouter(prefix="/read")


# Post - Insert a data point
@write_router.post(
    "/{bucket}/insert",
    summary="Insert sensor data into a bucket.",
    responses={
        201: {"description": "Successfully Inserted Into Bucket."},
        400: {"description": "Bad data requested."},
        404: {"description": "Bucket not found."},
        503: {"description": "InfluxDB Not Available"},
    },
)

async def insert_bucket(
    request: InsertMeasurementRequest, bucket: str) -> InsertMeasurementResponse:
    client = get_influx_client(bucket)
    await handle_influx_operation(
        client.record_sensor_values,
        time=request.time,
        sensor_id=request.sensor_id,
        data =request.data
    )
    return InsertMeasurementResponse(
        time=request.time,
        bucket=bucket,
        sensor_id=request.sensor_id,
        data =request.data
    )



# GET with sensor id
@read_router.get(
    "/{bucket}/sensor/{sensor_id}",
    summary="Get data for a specific sensor ID.",
    responses={
        200: {"description": "Successfully retrieved sensor data."},
        404: {"description": "Bucket or sensor data not found."},
        503: {"description": "InfluxDB Not Available"},
    },
)

async def get_data_by_sensor(bucket: str, sensor_id: int) -> ListResponse:
    client = get_influx_client(bucket)
    records = await handle_influx_operation(
        client.get_sensor_data, sensor_id=sensor_id
    )
    print("#############################  RECORDS ",records)
    return ListResponse(bucket=bucket, records=records)

# Get - Bucket content as a list
@read_router.get(
    "/{bucket}/list",
    summary="Lists a bucket's contents.",
    responses={
        200: {"description": "Successfully Listed Bucket."},
        404: {"description": "Bucket not found."},
        503: {"description": "InfluxDB Not Available"},
    },
)
async def list_bucket(bucket: str) -> ListResponse:
    client = get_influx_client(bucket)
    records = await handle_influx_operation(client.list_sensor_data)
    return ListResponse(bucket=bucket, records=records)



