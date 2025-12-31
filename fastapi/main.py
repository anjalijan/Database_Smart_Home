 

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from routers.notification_router import router as notification_router
from routers.user_router import router as user_router
from routers.mongodb_crud_router import router as mongodb_crud_router
import secrets

app = FastAPI()

security = HTTPBasic()

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, "admin")
    correct_password = secrets.compare_digest(credentials.password, "admin")
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

app.include_router(notification_router, prefix="/notifications", tags=["Notifications"], dependencies=[Depends(authenticate)])
app.include_router(user_router, prefix="/users", tags=["Users"], dependencies=[Depends(authenticate)])
app.include_router(mongodb_crud_router, prefix="/logs", tags=["MongoDB CRUD"], dependencies=[Depends(authenticate)])

@app.get("/")
async def root():
    return {"message": "Welcome to the Government Notifications API"}
