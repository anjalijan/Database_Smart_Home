from contextlib import contextmanager
#from database import get_db_connection
from fastapi import HTTPException
import psycopg
#import psycopg2.extras
import psycopg
from psycopg.rows import dict_row  

from fastapi import HTTPException
from loguru import logger
from influx.database import InfluxSensorClient, InfluxNotAvailableException, BucketNotFoundException, BadQueryException
from influx.config import settings

"""
for Postgres database

"""
async def execute_query(conn, 
                        query, 
                        params=None, 
                        fetch_one=False, 
                        fetch_all=False, 
                        as_dict=False,
                        reset_query=None):
    
    async with conn.cursor(row_factory=dict_row) as cur:
        await cur.execute(query, params or ())
        if reset_query:
            await cur.execute(reset_query)  # Execute the reset query
        if fetch_one:
            result = await cur.fetchone()
            return result  
        if fetch_all:
            result = await cur.fetchall()
            return result  
        await conn.commit()
    return None


def raise_not_found_error(entity: str):
    raise HTTPException(status_code=404, detail=f"{entity} not found")

def raise_bad_request_error(message: str):
    raise HTTPException(status_code=400, detail=message)

"""
for Influxdb database

"""
def get_influx_client(bucket: str) -> InfluxSensorClient:
    return InfluxSensorClient(
        bucket=bucket, 
        url=settings.influx_url, 
        token=settings.influx_token, 
        org=settings.influx_org
    )

async def handle_influx_operation(operation, *args, **kwargs):
    try:
        result = await operation(*args, **kwargs)
        logger.debug(f"Operation succeeded with result: {result}")
        return result
    except (InfluxNotAvailableException, BucketNotFoundException, BadQueryException) as e:
        logger.error(f"Operation failed: {e}")
        raise HTTPException(status_code=e.STATUS_CODE, detail=e.DESCRIPTION)


