from pydantic import BaseModel, Field
from typing import List,Optional,Dict,Any
from datetime import datetime


class InfluxRecord(BaseModel):
    time:datetime
    value: float
    field: str
    measurement:str
    sensor_id: int

class InsertMeasurementRequest(BaseModel):
    sensor_id: int  
    time: datetime  
    data: Dict[str, Any]  

class InsertMeasurementResponse(BaseModel):
    time: datetime  
    bucket: str 
    sensor_id: int 
    data: Dict[str, Any]  

    class Config:
        from_attributes = True

class ListResponse(BaseModel):
    bucket: str
    records: List[InfluxRecord]

    class Config:
        from_attributes = True
