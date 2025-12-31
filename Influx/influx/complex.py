from fastapi import APIRouter, Request, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel
from utils import execute_query
from influx.schemas import ListResponse, InfluxRecord
from influx.database import InfluxNotAvailableException, BucketNotFoundException, BadQueryException
from influxdb_client import InfluxDBClient
from influxdb_client.rest import ApiException
from influx.config import settings


class InfluxComplexClient:
    MEASUREMENT_NAME: str = settings.influx_environment

    def __init__(self, bucket: str, token: str, org: str, url: str) -> None:
        self.bucket = bucket
        self._client = InfluxDBClient(url=url, token=token, org=org)

    async def get_mean_sensor_data(
        self, sensor_id: int, interval: str
    ) -> List[InfluxRecord]:
        query = f"""from(bucket: "{self.bucket}")\
  |> range(start: -30h, stop: -1m)\
  |> filter(fn: (r) => r["_measurement"] == "{InfluxComplexClient.MEASUREMENT_NAME}")\
  |> filter(fn: (r) => r["sensor_id"] == "{sensor_id}")\
  |> aggregateWindow(every: {interval}, fn: mean, createEmpty: false)\
  |> yield(name: "mean")
  """
        return await self._query(query)

    async def _query(self, query: str = "") -> List[InfluxRecord]:
        query_api = self._client.query_api()
        try:
            result = query_api.query(query=query)
        except ApiException as e:
            if e.status and e.status == 400:
                raise BadQueryException()
            if e.status and e.status == 404:
                raise BucketNotFoundException()
            raise InfluxNotAvailableException()

        results = []
        for table in result:
            for record in table.records:
                result_point = InfluxRecord(
                    time=record.values.get("_time"),
                    value=record.values.get("_value"),
                    field=record.values.get("_field"),
                    measurement=record.values.get("_measurement"),
                    sensor_id=record.values.get("sensor_id")
                )
                results.append(result_point)
        return results


sensor_data_router = APIRouter(prefix="/complex")

GET_APPLIANCES_BY_USER_QUERY = """
SELECT sensorid, interval
FROM subscriptions
WHERE userid = %s
"""


@sensor_data_router.get("/user/{user_id}/appliance-data", summary="Get user appliance data and sensor data")
async def get_user_appliance_data(user_id: int, request: Request):
    """
    Fetch appliances for a user from PostgreSQL and their data from InfluxDB.
    """
    # Query PostgreSQL to get appliance IDs and intervals for the user
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            GET_APPLIANCES_BY_USER_QUERY,
            params=(user_id,),
            fetch_all=True,
            as_dict=True,
        )

    if not result:
        raise HTTPException(status_code=404, detail="User not found or no appliances associated")

    influx_client = InfluxComplexClient(
        bucket=settings.influx_bucket,
        token=settings.influx_token,
        org=settings.influx_org,
        url=settings.influx_url
    )

   
    sensor_data = []
    for row in result:
        sensor_id = row["sensorid"]
        interval = row["interval"]
        interval_str = f"{interval}m"  
        try:
            sensor_data_for_sensor = await influx_client.get_mean_sensor_data(
                sensor_id=sensor_id, interval=interval_str
            )
            sensor_data.append({"sensor_id": sensor_id, "sensor_data": sensor_data_for_sensor})
        except (BucketNotFoundException, BadQueryException, InfluxNotAvailableException) as e:
            sensor_data.append(
                {"sensor_id": sensor_id, "error": str(e)}
            )

    return {"user_id": user_id, "interval": interval, "sensor_data": sensor_data}
