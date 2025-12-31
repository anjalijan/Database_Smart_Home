#Postgres imports
from fastapi import FastAPI,Depends, HTTPException, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from postgres.routes.sensors import router as sensor_router
from postgres.routes.complex import router as complex_router
from postgres.routes.subscriptions import router as subscription_router
from psycopg_pool import AsyncConnectionPool
from contextlib import asynccontextmanager
from postgres.database import get_conn_str
from postgres.database import get_conn_str
from utils import execute_query

#InfluxDB imports
from fastapi import FastAPI
from influx.routes import read_router,write_router
from influx.complex import sensor_data_router

"""
FastAPI Entry point
"""
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.async_pool = AsyncConnectionPool(conninfo=get_conn_str())
    yield
    await app.async_pool.close()
app = FastAPI(lifespan=lifespan)
# Authentication for all the routers
security = HTTPBasic()

async def authenticate_user(credentials: HTTPBasicCredentials, conn):
    query = "SELECT password FROM Users WHERE userid = %(userid)s"  
    params = {"userid": credentials.username}
    user = await execute_query(conn, query, params=params, fetch_one=True, as_dict=True)
    if not user:
        return False
    if user['password'] == credentials.password:
        return True
    return False

# Global authentication dependency
async def get_current_user(credentials: HTTPBasicCredentials = Depends(security), request: Request = None):
    async with request.app.async_pool.connection() as conn:
        is_authenticated = await authenticate_user(credentials, conn)
        if not is_authenticated:
            raise HTTPException(status_code=401, detail="Invalid credentials") 
    return credentials  

#Routers
app.include_router(sensor_router, prefix="/sensors", tags=["Sensors"], dependencies=[Depends(get_current_user)])
app.include_router(complex_router, prefix="/complex", tags=["Complex"], dependencies=[Depends(get_current_user)])
app.include_router(subscription_router, prefix="/subscriptions", tags=["Subscriptions"], dependencies=[Depends(get_current_user)])

app.include_router(read_router, tags=["Influxdb"], dependencies=[Depends(get_current_user)])
app.include_router(write_router, tags=["Influxdb"], dependencies=[Depends(get_current_user)])
app.include_router(sensor_data_router, tags=["Influxdb"], dependencies=[Depends(get_current_user)])
