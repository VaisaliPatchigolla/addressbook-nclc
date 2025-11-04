import os
import psycopg2
from psycopg2.extras import RealDictCursor

def get_db_connection():
    """Create and return a database connection"""
    conn = psycopg2.connect(
        host=os.environ.get('PGHOST'),
        database=os.environ.get('PGDATABASE'),
        user=os.environ.get('PGUSER'),
        password=os.environ.get('PGPASSWORD'),
        port=os.environ.get('PGPORT')
    )
    return conn

def get_db_cursor(conn, dict_cursor=True):
    """Get a cursor from the connection"""
    if dict_cursor:
        return conn.cursor(cursor_factory=RealDictCursor)
    return conn.cursor()
