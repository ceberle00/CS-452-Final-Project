import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()

CONNECTION = os.getenv("DATABASE_URL")

conn = psycopg2.connect(CONNECTION)
cursor = conn.cursor()

cursor.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public';
""")

print(cursor.fetchall())

cursor.close()
conn.close()