import os
import psycopg2
from dotenv import load_dotenv
import json
from psycopg2.extras import Json

load_dotenv()

CONNECTION = os.getenv("DATABASE_URL")


def add_to_books_table(cursor, file_path= "../../data/cleaned/cleaned_books_json.json"):
    with open(file_path, "r", encoding="utf-8") as input_file:
        sql_command = """
            INSERT INTO books (book_id, title, authors, description, image_url, average_rating, ratings_count, text_reviews_count, publication_year, num_pages)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (book_id) DO NOTHING;"""
        for i, line in enumerate(input_file):
            data = json.loads(line);
            cursor.execute(sql_command, (
                data.get("book_id"),
                data.get("title"),
                Json(data.get("authors")),
                data.get("description"),
                data.get("image_url"),
                data.get("average_rating"),
                data.get("ratings_count"),
                data.get("text_reviews_count"),
                data.get("publication_year") or None,
                data.get("num_pages") or None
            ))

def add_to_reviews_table(cursor,file_path="../../data/cleaned/cleaned_reviews_json.json"):
    cursor.execute("SELECT book_id FROM books;")
    book_ids = {row[0] for row in cursor.fetchall()}

    total_reviews = 0
    inserted_reviews = 0
    missing_books = 0
    duplicate_reviews = 0

    sql_command = """
        INSERT INTO reviews (
            review_id, rating, review_text,
            user_id, n_votes, book_id
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (review_id) DO NOTHING;
    """

    with open(file_path, "r", encoding="utf-8") as input_file:
        for line in input_file:
            total_reviews += 1
            data = json.loads(line)

            if total_reviews % 100000 == 0:
                print(f"Processed {total_reviews} reviews")

            # Skip reviews whose books do not exist
            if data.get("book_id") not in book_ids:
                missing_books += 1
                continue

            cursor.execute(sql_command, (
                data.get("review_id"),
                data.get("rating"),
                data.get("review_text"),
                data.get("user_id"),
                data.get("n_votes"),
                data.get("book_id")
            ))

            if cursor.rowcount == 1:
                inserted_reviews += 1
            else:
                duplicate_reviews += 1
    print("Total reviews:", total_reviews)
    print("Inserted reviews:", inserted_reviews)
    print("Skipped due to missing books:", missing_books)
    print("Duplicate reviews:", duplicate_reviews)

def main():
    conn = psycopg2.connect(CONNECTION)
    cursor = conn.cursor()


    cursor.execute("SELECT COUNT(*) FROM books;")
    print("Total books in database:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM reviews;")
    print("Total reviews in database:", cursor.fetchone()[0])

    cursor.close()
    conn.close()


main();