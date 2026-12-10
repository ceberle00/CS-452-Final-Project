import os
from dotenv import load_dotenv
import psycopg2

load_dotenv();

CONNECTION = os.getenv("DATABASE_URL")

conn = psycopg2.connect(CONNECTION)
cursor = conn.cursor()

CREATE_BOOK_TABLE = """
CREATE TABLE IF NOT EXISTS books (
    book_id VARCHAR PRIMARY KEY,
    title TEXT,
    authors JSONB,
    description TEXT,
    image_url TEXT,
    average_rating DECIMAL,
    ratings_count INTEGER,
    text_reviews_count INTEGER,
    publication_year INTEGER,
    num_pages INTEGER
)
"""

CREATE_REVIEW_TABLE = """
CREATE TABLE IF NOT EXISTS reviews (
    review_id VARCHAR PRIMARY KEY,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT NOT NULL,
    user_id VARCHAR NOT NULL,
    n_votes INTEGER,
    book_id VARCHAR NOT NULL REFERENCES books(book_id)
)
"""

#maybe come back to
CREATE_BOOK_ANALYSIS_TABLE = """
CREATE TABLE IF NOT EXISTS book_analysis (
    book_id VARCHAR PRIMARY KEY,
    score DECIMAL,
    sentiment TEXT,
    FOREIGN KEY (book_id) REFERENCES books(book_id)
)
"""

CREATE_REVIEW_INDEX = """
CREATE INDEX IF NOT EXISTS idx_reviews_book_id
ON reviews(book_id)
"""

conn.autocommit = True
cursor.execute(CREATE_BOOK_TABLE)
cursor.execute(CREATE_REVIEW_TABLE)
cursor.execute(CREATE_BOOK_ANALYSIS_TABLE)
cursor.execute(CREATE_REVIEW_INDEX)

conn.commit()
conn.close()