from pydantic_settings import BaseSettings
from pydantic import SecretStr
from dotenv import load_dotenv
import os

"""
Reusable set of serttings for the client

"""
load_dotenv()
class Settings(BaseSettings):
    influx_url: str = os.environ.get("INFLUXDB_URL")
    influx_token: str = os.environ.get("INFLUXDB_TOKEN")
    influx_org: str = os.environ.get("INFLUXDB_ORG")
    influx_bucket:str= os.environ.get("INFLUXDB_BUCKET")
    influx_environment:str = os.environ.get("INFLUXDB_ENVIRONMENT")


settings = Settings()
