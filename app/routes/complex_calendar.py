from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from psycopg2.extras import RealDictCursor
from database import get_db_connection
import bcrypt

router = APIRouter(tags=["Complex Queries"])

security = HTTPBasic()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

@router.get("/user/events/count",
            description="Get user main and sub calender count", 
            summary="Get user main and sub calender count")
async def get_user_events_count(credentials: HTTPBasicCredentials = Depends(security)):
    conn = get_db_connection()
    try:
        query = "SELECT user_password FROM AccessRights WHERE UserID = %s;"
        with conn.cursor() as cur:
            cur.execute(query, (credentials.username,))
            result = cur.fetchone()
            if not result or not verify_password(credentials.password, result[0]):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials",
                    headers={"WWW-Authenticate": "Basic"}
                )

        user_id = int(credentials.username)
        query = """
        SELECT
            'Main Calendar Events' as event_type,
            COUNT(*) as count
        FROM Calendar c
        JOIN HouseUser hu ON c.HouseID = hu.HouseID
        WHERE hu.UserID = %s
        UNION ALL
        SELECT
            'Sub Calendar Events' as event_type,
            COUNT(*) as count
        FROM calendar_entries ce
        JOIN Calendar c ON ce.calendarid = c.CalendarID
        JOIN HouseUser hu ON c.HouseID = hu.HouseID
        WHERE hu.UserID = %s;
        """
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, (user_id, user_id))
            return cur.fetchall()
    finally:
        conn.close()

@router.get("/house/{house_id}/events",
            description="Get all events with respective House", 
            summary="Get all events with respective House")
async def get_house_events(house_id: int, credentials: HTTPBasicCredentials = Depends(security)):
    conn = get_db_connection()
    try:
        query = """
        SELECT user_password FROM AccessRights ar
        JOIN HouseUser hu ON ar.UserID = hu.UserID
        WHERE ar.UserID = %s AND hu.HouseID = %s;
        """
        with conn.cursor() as cur:
            cur.execute(query, (credentials.username, house_id))
            result = cur.fetchone()
            if not result or not verify_password(credentials.password, result[0]):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials or not a house member",
                    headers={"WWW-Authenticate": "Basic"}
                )

        query = """
        SELECT
            c.CalendarID,
            c.Title as calendar_title,
            c.Description as calendar_description,
            ce.entry_id,
            ce.title as entry_title,
            ce.description as entry_description,
            ce.start_time,
            ce.end_time,
            ce.is_recurring,
            ce.recurrence_pattern
        FROM Calendar c
        LEFT JOIN calendar_entries ce ON c.CalendarID = ce.calendarid
        WHERE c.HouseID = %s
        ORDER BY c.CreatedAt DESC, ce.start_time ASC;
        """
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, (house_id,))
            return cur.fetchall()
    finally:
        conn.close()
