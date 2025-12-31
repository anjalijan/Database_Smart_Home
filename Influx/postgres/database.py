import os
from dotenv import load_dotenv
from utils import execute_query

# Load variables from .env file
load_dotenv()

# Database configuration
def get_conn_str():
    dbname = os.getenv('POSTGRES_DB')
    user = os.getenv('POSTGRES_USER')
    password = os.getenv('POSTGRES_PASSWORD')
    host = os.getenv('POSTGRES_HOST')
    port = os.getenv('POSTGRES_PORT')

    # Check if any environment variable is missing
    if not all([dbname, user, password, host, port]):
        raise ValueError("One or more required environment variables are missing for the PostgreSQL connection.")
    return f"dbname={dbname} user={user} password={password} host={host} port={port}"

