import os
from unittest import result
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import Json
import requests

load_dotenv();

CONNECTION = os.getenv("DATABASE_URL")
JEV_API_KEY = os.getenv("JEV_API_KEY")


#FILLLING IN FROM BOOKS/REVIEWS WE ALREADY HAVE
#select book_id from review_analysis
def get_candidate_books(cursor):
    val = """
        SELECT DISTINCT r.book_id
        FROM reviews r
        JOIN review_analysis ra
            ON r.review_id = ra.review_id;
    """
    cursor.execute(val)
    book_ids = [row[0] for row in cursor.fetchall()]

    return book_ids

def get_additional_reviews(cursor, book_id, limit=5):
    val = """
        SELECT review_id, rating, review_text
        FROM reviews
        WHERE book_id = %s
        AND LENGTH(review_text) BETWEEN 100 AND 2000
        AND review_id NOT IN (
            SELECT review_id FROM review_analysis
        )
        ORDER BY n_votes DESC
        LIMIT %s;
    """
    cursor.execute(val, (book_id, limit))
    return cursor.fetchall()





def create_review_analysis_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_analysis (
            review_id VARCHAR PRIMARY KEY
                REFERENCES reviews(review_id),
            quality_score FLOAT NOT NULL
                CHECK (quality_score BETWEEN 1 AND 5),
            confidence FLOAT NOT NULL
                CHECK (confidence BETWEEN 0 AND 1),
            analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

def get_sample_reviews(cursor, limit=10):
    cursor.execute("""
        SELECT review_id, book_id, rating, review_text
        FROM reviews
        WHERE rating >= 4
        AND LENGTH(review_text) BETWEEN 100 AND 2000
        AND review_id NOT IN (
            SELECT review_id FROM review_analysis
        )
        AND (
            review_text ILIKE '%%guilty pleasure%%'
            OR review_text ILIKE '%%terrible writing%%'
            OR review_text ILIKE '%%poorly written%%'
            OR review_text ILIKE '%%plot holes%%'
            OR review_text ILIKE '%%bad writing%%'
            OR review_text ILIKE '%%bad but%%'
            OR review_text ILIKE '%%awful writing%%'
            OR review_text ILIKE '%%so bad it''s good%%'
            OR review_text ILIKE '%%hot mess%%'
            OR review_text ILIKE '%%laughably bad%%'
            OR review_text ILIKE '%%badly written%%'
            OR review_text ILIKE '%%despite its flaws%%'
        )
        ORDER BY n_votes DESC
        LIMIT %s;
    """, (limit,))

    return cursor.fetchall()


def save_review_analysis(cursor, review_id, quality_score, confidence):
    cursor.execute("""
        INSERT INTO review_analysis (review_id, quality_score, confidence)
        VALUES (%s, %s, %s)
        ON CONFLICT (review_id) DO UPDATE
        SET quality_score = EXCLUDED.quality_score,
            confidence = EXCLUDED.confidence,
            analyzed_at = CURRENT_TIMESTAMP;
    """, (review_id, quality_score, confidence))
    
def classify_review(review_text):

    url = "https://api.getjevai.com/v1/decisions"

    headers = {
        "Authorization": f"Bearer {JEV_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "state": {
            "review": review_text
        },
        "questions": {
            "quality": {
                "type": "score",
                "instructions": """
                    Evaluate the reviewer's perception of
                    the book's writing quality.

                    Consider plot, prose, dialogue,
                    and character development.

                    Do not consider the reviewer's
                    enjoyment when determining quality.
                """,
                "criteria": [
                    "Very poor writing",
                    "Below-average writing",
                    "Average or mixed writing quality",
                    "Above-average writing",
                    "Exceptional writing"
                ]
            }
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    if response.status_code != 200:
        print("Status:", response.status_code)
        print("Error:", response.text)
        print("Review length:", len(review_text))
    response.raise_for_status()
    

    result = response.json()

    quality_score = result["answers"]["quality"]["score"] + 1
    confidence = result["answers"]["quality"]["confidence"]

    print("Quality score:", quality_score)
    print("Confidence:", confidence)
    print("Credits remaining:", result["credits_remaining"])

    return round(quality_score, 2), confidence

def main():
    conn = psycopg2.connect(CONNECTION)
    cursor = conn.cursor()

    results = get_candidate_books(cursor)

    for book_id in results:
        print(f"Analyzing book: {book_id}")

        reviews = get_additional_reviews(cursor, book_id, limit=2)

        for review in reviews:
            review_id, rating, review_text = review

            quality_score, confidence = classify_review(review_text)

            save_review_analysis(
                cursor,
                review_id,
                quality_score,
                confidence
            )

            conn.commit()

            print(f"Saved review: {review_id}")
            print(f"Rating: {rating}")
            print(f"SBI score: {rating - quality_score:.2f}")
            print("-" * 40)

    cursor.close()
    conn.close()

main()