from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import JSONResponse
from psycopg2.extras import RealDictCursor
from database import get_db_connection
import bcrypt

router = APIRouter(
    tags=["Calendar"]
)

security = HTTPBasic()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

@router.get("/")
async def root():
    return {"message": "Welcome to the Calendar API"}
@router.get("/user/calendars", description="Get User Main Calendar", summary="Get User Main Calendar")
async def get_user_calendars(credentials: HTTPBasicCredentials = Depends(security)):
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
        SELECT DISTINCT c.*
        FROM Calendar c
        JOIN HouseUser hu ON c.HouseID = hu.HouseID
        WHERE hu.UserID = %s
        AND (hu.EndDate IS NULL OR hu.EndDate >= CURRENT_DATE)
        ORDER BY c.CreatedAt DESC;
        """
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, (user_id,))
            return cur.fetchall()
    finally:
        conn.close()
    

@router.get("/user/calendar/entries", tags=["Calendar"], description="Get User Sub Calendars Entries", summary="Get User Sub Calendars Entries" )
async def get_user_calendar_entries(
    credentials: HTTPBasicCredentials = Depends(security)
):
    conn = get_db_connection()
    try:
        # Verify user credentials
        query = """
        SELECT user_password FROM AccessRights 
        WHERE UserID = %s;
        """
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
        # Get all calendar entries for calendars the user has access to
        query = """
        SELECT ce.* 
        FROM calendar_entries ce
        JOIN Calendar c ON ce.calendarid = c.CalendarID
        JOIN HouseUser hu ON c.HouseID = hu.HouseID
        JOIN AccessRights ar ON ar.CalendarID = c.CalendarID
        WHERE ar.UserID = %s 
        AND hu.UserID = %s
        AND (hu.EndDate IS NULL OR hu.EndDate >= CURRENT_DATE)
        ORDER BY ce.start_time ASC;
        """
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, (user_id, user_id))
            return cur.fetchall()
    finally:
        conn.close()


# 2. Create Main Calendar
@router.post("/calendar", tags=["Calendar"],description="Create Main Calendar",summary="Create Main Calendar")
async def create_calendar(
    calendar: dict,
    credentials: HTTPBasicCredentials = Depends(security)
):
    conn = get_db_connection()
    try:
        # Verify user credentials
        query = """
        SELECT user_password FROM AccessRights 
        WHERE UserID = %s;
        """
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
        
        # Check access level permission
        access_query = """
        SELECT AccessLevel 
        FROM AccessRights 
        WHERE UserID = %s;
        """
        with conn.cursor() as cur:
            cur.execute(access_query, (user_id,))
            access = cur.fetchone()
            if not access or access[0] not in ['admin', 'edit']:
                raise HTTPException(
                    status_code=403, 
                    detail="Insufficient permissions - requires admin or edit access"
                )

            # Verify house membership
            house_query = """
            SELECT 1 FROM HouseUser 
            WHERE UserID = %s AND HouseID = %s 
            AND (EndDate IS NULL OR EndDate >= CURRENT_DATE);
            """
            cur.execute(house_query, (user_id, calendar['house_id']))
            if not cur.fetchone():
                raise HTTPException(status_code=403, detail="Not authorized for this house")
            
            # Create calendar
            insert_query = """
            INSERT INTO Calendar (HouseID, UserID, Title, Description)
            VALUES (%s, %s, %s, %s)
            RETURNING CalendarID;
            """
            cur.execute(insert_query, (
                calendar['house_id'],
                user_id,
                calendar['title'],
                calendar.get('description')
            ))
            calendar_id = cur.fetchone()[0]
            conn.commit()
            return {"calendar_id": calendar_id}
    finally:
        conn.close()

# 3. Create Calendar Entry
@router.post("/calendar/{calendar_id}/entries",tags=["Calendar"],description="Create Sub Calendar Entry",summary="Create Sub Calendar Entry")
async def create_calendar_entry(
    calendar_id: int,
    entry: dict,
    credentials: HTTPBasicCredentials = Depends(security)
):
    conn = get_db_connection()
    try:
        # Verify user and access level
        access_query = """
        SELECT ar.AccessLevel 
        FROM AccessRights ar
        WHERE ar.UserID = %s AND ar.CalendarID = %s;
        """
        with conn.cursor() as cur:
            cur.execute(access_query, (credentials.username, calendar_id))
            access = cur.fetchone()
            if not access or access[0] not in ['admin', 'edit']:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            
            # Create entry
            query = """
            INSERT INTO calendar_entries (
                calendarid, title, description, start_time, 
                end_time, is_recurring, recurrence_pattern
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING entry_id;
            """
            cur.execute(query, (
                calendar_id,
                entry['title'],
                entry.get('description'),
                entry['start_time'],
                entry['end_time'],
                entry.get('is_recurring', False),
                entry.get('recurrence_pattern')
            ))
            entry_id = cur.fetchone()[0]
            conn.commit()
            return {"entry_id": entry_id}
    finally:
        conn.close()

# 4. Update Calendar
@router.put("/calendar/{calendar_id}", tags=["Calendar"],description="Update Main Calendar",summary="Update Main Calendar")
async def update_calendar(
    calendar_id: int,
    calendar: dict,
    credentials: HTTPBasicCredentials = Depends(security)
):
    conn = get_db_connection()
    try:
        # Verify access rights
        access_query = """
        SELECT ar.AccessLevel 
        FROM AccessRights ar
        WHERE ar.UserID = %s AND ar.CalendarID = %s;
        """
        with conn.cursor() as cur:
            cur.execute(access_query, (credentials.username, calendar_id))
            access = cur.fetchone()
            if not access or access[0] not in ['admin', 'edit']:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            
            query = """
            UPDATE Calendar 
            SET Title = %s, Description = %s, UpdatedAt = CURRENT_TIMESTAMP
            WHERE CalendarID = %s;
            """
            cur.execute(query, (
                calendar['title'],
                calendar.get('description'),
                calendar_id
            ))
            conn.commit()
            return {"message": "Calendar updated successfully"}
    finally:
        conn.close()

# 5. Update Calendar Entry
@router.put("/calendar/entry/{entry_id}",tags=["Calendar"],description="Update Sub Calendar Entry", summary="Update Sub Calendar Entry")
async def update_calendar_entry(
    entry_id: int,
    entry: dict,
    credentials: HTTPBasicCredentials = Depends(security)
):
    conn = get_db_connection()
    try:
        # Check access rights
        access_query = """
        SELECT ar.AccessLevel 
        FROM calendar_entries ce
        JOIN Calendar c ON ce.calendarid = c.CalendarID
        JOIN AccessRights ar ON ar.CalendarID = c.CalendarID
        WHERE ce.entry_id = %s AND ar.UserID = %s;
        """
        with conn.cursor() as cur:
            cur.execute(access_query, (entry_id, credentials.username))
            access = cur.fetchone()
            if not access or access[0] not in ['admin', 'edit']:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            
            query = """
            UPDATE calendar_entries 
            SET title = %s, description = %s, start_time = %s, end_time = %s,
                is_recurring = %s, recurrence_pattern = %s, updated_at = CURRENT_TIMESTAMP
            WHERE entry_id = %s;
            """
            cur.execute(query, (
                entry['title'],
                entry.get('description'),
                entry['start_time'],
                entry['end_time'],
                entry.get('is_recurring', False),
                entry.get('recurrence_pattern'),
                entry_id
            ))
            conn.commit()
            return {"message": "Entry updated successfully"}
    finally:
        conn.close()

# 6. Delete Calendar
@router.delete("/calendar/{calendar_id}",tags=["Calendar"],description="Delete Main Calendar",summary="Delete Main Calendar")
async def delete_calendar(
    calendar_id: int,
    credentials: HTTPBasicCredentials = Depends(security)
):
    conn = get_db_connection()
    try:
        # Verify admin access
        access_query = """
        SELECT ar.AccessLevel 
        FROM AccessRights ar
        WHERE ar.UserID = %s AND ar.CalendarID = %s;
        """
        with conn.cursor() as cur:
            cur.execute(access_query, (credentials.username, calendar_id))
            access = cur.fetchone()
            if not access or access[0] != 'admin':
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            
            query = "DELETE FROM Calendar WHERE CalendarID = %s;"
            cur.execute(query, (calendar_id,))
            conn.commit()
            return {"message": "Calendar and all entries deleted successfully"}
    finally:
        conn.close()

# 7. Delete Calendar Entry
@router.delete("/calendar/entry/{entry_id}",tags=["Calendar"],description="Delete Sub Calendar Entry",summary="Delete Sub Calendar Entry")
async def delete_calendar_entry(
    entry_id: int,
    credentials: HTTPBasicCredentials = Depends(security)
):
    conn = get_db_connection()
    try:
        # Check admin access
        access_query = """
        SELECT ar.AccessLevel 
        FROM calendar_entries ce
        JOIN Calendar c ON ce.calendarid = c.CalendarID
        JOIN AccessRights ar ON ar.CalendarID = c.CalendarID
        WHERE ce.entry_id = %s AND ar.UserID = %s;
        """
        with conn.cursor() as cur:
            cur.execute(access_query, (entry_id, credentials.username))
            access = cur.fetchone()
            if not access or access[0] != 'admin':
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            
            query = "DELETE FROM calendar_entries WHERE entry_id = %s;"
            cur.execute(query, (entry_id,))
            conn.commit()
            return {"message": "Entry deleted successfully"}
    finally:
        conn.close()
