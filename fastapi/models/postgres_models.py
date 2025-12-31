import psycopg2
from psycopg2.extras import RealDictCursor

def connect_to_db():
    return psycopg2.connect(
        dbname="smart_home_system",
        user="postgres_user",
        password="12345",
        host="postgres"
    )

def fetch_users():
    with connect_to_db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM users")
            return cur.fetchall()

def fetch_houses():
    with connect_to_db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM house")
            return cur.fetchall()

def user_exists(user_id: int) -> bool:
    """
    Check if a user exists in the PostgreSQL database.
    """
    with connect_to_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT EXISTS (SELECT 1 FROM users WHERE userid = %s)", (user_id,))
            return cur.fetchone()[0]
        
def fetch_house_user_relationship():
    """
    Fetch the relationship between houses and users from the HouseUser table.
    """
    connection = psycopg2.connect(
        dbname="smart_home_system",
        user="postgres_user",
        password="12345",
        host="postgres",
         
    )
    cursor = connection.cursor(cursor_factory=RealDictCursor)
    query = """
        SELECT hu.houseid, hu.userid, u.firstname, u.lastname, u.email
        FROM houseuser hu
        JOIN users u ON hu.userid = u.userid;
    """
    cursor.execute(query)
    house_users = cursor.fetchall()
    cursor.close()
    connection.close()
    return house_users
