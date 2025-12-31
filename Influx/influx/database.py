from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from influxdb_client.rest import ApiException

# from pydantic import SecretStr
from typing import List, Any
from loguru import logger
from urllib3.exceptions import NewConnectionError
from influx.schemas import InfluxRecord
from datetime import datetime
from influx.config import settings


# Handle errors
class InfluxNotAvailableException(Exception):
    STATUS_CODE = 503
    DESCRIPTION = "Unable to connect to influx."


class BucketNotFoundException(Exception):
    STATUS_CODE = 404
    DESCRIPTION = "Bucket Not Found."


class BadQueryException(Exception):
    STATUS_CODE = 400
    DESCRIPTION = "Bad Query."


class InfluxSensorClient:
    MEASUREMENT_NAME: str = settings.influx_environment

    def __init__(self, bucket: str, token: str, org: str, url: str) -> None:
        self.bucket = bucket
        self._client = InfluxDBClient(url=url, token=token, org=org)

    async def record_sensor_values(
        self,
        time: datetime,  
        sensor_id: int,  
        data: dict,  
    ) -> None:
        try:
            data_point = Point(self.MEASUREMENT_NAME) \
                .time(time) 
            data_point.tag("sensor_id", str(sensor_id)) 
            for field_name, value in data.items():
                data_point.field(field_name, value)

            await self._insert(data_point)
            print(f"Successfully inserted data for sensor {sensor_id} at {time}")
        except Exception as e:
            print(f"Error recording sensor data: {e}")

       
    async def get_sensor_data(
        self,sensor_id: int = None,)-> List[dict]:
        query = f'from(bucket: "{self.bucket}")\
  |> range(start: -24h, stop: -1m)\
  |> filter(fn: (r) => r["_measurement"] == "{InfluxSensorClient.MEASUREMENT_NAME}")\
  |> filter(fn: (r) => r["sensor_id"] == "{sensor_id}")'
        return await self._query(query)
        
        
    # Public Method
    async def list_sensor_data(self) -> List[dict]:
        query = f'from(bucket: "{self.bucket}")\
  |> range(start: -24h, stop: -1m)\
  |> filter(fn: (r) => r["_measurement"] == "{InfluxSensorClient.MEASUREMENT_NAME}")'
        return await self._query(query)


    # Private Method
    async def _insert(self, data_point: Point) -> Any:
        write_api = self._client.write_api(write_options=SYNCHRONOUS)
        try:
            result = write_api.write(bucket=self.bucket, record=data_point)
        except NewConnectionError:
            raise InfluxNotAvailableException()
        except ApiException as e:
            if e.status and e.status == 400:
                raise BadQueryException()
            if e.status and e.status == 404:
                raise BucketNotFoundException()
            raise InfluxNotAvailableException()
        return result

    # Private Method
    async def _query(self, query: str = "") -> List[InfluxRecord]:
        logger.debug(f"Running {query=}")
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

       
        