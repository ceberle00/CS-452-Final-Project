import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()

CONNECTION = os.getenv("DATABASE_URL")

conn = psycopg2.connect(CONNECTION)
cursor = conn.cursor()

cursor.execute("TRUNCATE TABLE reviews, books, book_analysis;")

conn.commit()
cursor.close()
conn.close()

print("Tables cleared successfully!")