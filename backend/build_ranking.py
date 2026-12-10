import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
CONNECTION = os.getenv("DATABASE_URL")

def join_reviews_and_analysis(cursor):
    print("Joining reviews and analysis tables...")
    val = """SELECT
        r.book_id,
        r.rating,
        ra.quality_score,
        ra.confidence,
        r.rating - ra.quality_score AS sbi_score
    FROM review_analysis ra
    JOIN reviews r ON ra.review_id = r.review_id
    ORDER BY sbi_score DESC;"""
    cursor.execute(val)
    return cursor.fetchall()

def get_book_analysis(cursor, book_id):
    val = """SELECT
                b.book_id,
                b.title,
                AVG(r.rating) AS avg_rating,
                AVG(ra.quality_score) AS avg_quality_score,
                AVG(ra.confidence) AS avg_confidence,
                AVG(r.rating - ra.quality_score) AS avg_sbi_score,
                COUNT(ra.review_id) AS num_reviews_for_book
            FROM books b
            JOIN reviews r ON b.book_id = r.book_id
            JOIN review_analysis ra ON r.review_id = ra.review_id
            WHERE b.book_id = %s AND ra.confidence >= 0.6
            GROUP BY b.book_id, b.title;"""
    cursor.execute(val, (book_id,))
    return cursor.fetchone();

def get_supporting_reviews(cursor, book_id):
    val = """SELECT
            r.review_id,
            r.review_text,
            r.rating,
            ra.quality_score,
            ra.confidence,
            r.rating - ra.quality_score AS sbi_score
            FROM reviews r
            JOIN review_analysis ra ON r.review_id = ra.review_id
            WHERE r.book_id = %s AND ra.confidence >= 0.6
            ORDER BY sbi_score DESC;"""
    cursor.execute(val, (book_id,))
    return cursor.fetchall()

def get_high_quality_books(cursor):
    val = """SELECT
                b.book_id,
                b.title,
                AVG(r.rating) AS avg_rating,
                AVG(ra.quality_score) AS avg_quality_score,
                AVG(ra.confidence) AS avg_confidence,
                AVG(r.rating - ra.quality_score) AS avg_sbi_score,
                COUNT(ra.review_id) AS num_reviews_for_book
            FROM books b
            JOIN reviews r ON b.book_id = r.book_id
            JOIN review_analysis ra ON r.review_id = ra.review_id
            WHERE ra.confidence >= 0.6
            GROUP BY b.book_id, b.title
            HAVING COUNT(ra.review_id) >= 3
            ORDER BY avg_quality_score DESC"""
    cursor.execute(val)
    return cursor.fetchall()

def search_books(cursor, title):
    val = """SELECT
                b.book_id,
                b.title
            FROM books b
            WHERE b.title ILIKE %s
            ORDER BY b.title
            LIMIT 20;"""
    cursor.execute(val, (f"%{title}%",))
    return cursor.fetchall();

def aggregate_book_scores(cursor):
    print("Aggregating book scores...")
    val = """SELECT
            b.book_id,
            b.title,
            AVG(r.rating) AS avg_rating,
            AVG(ra.quality_score) AS avg_quality_score,
            AVG(ra.confidence) AS avg_confidence,
            AVG(r.rating - ra.quality_score) AS avg_sbi_score,
            COUNT(ra.review_id) AS num_reviews_for_book
        FROM books b
        JOIN reviews r ON b.book_id = r.book_id
        JOIN review_analysis ra ON r.review_id = ra.review_id
        WHERE ra.confidence >= 0.6
        GROUP BY b.book_id, b.title
        HAVING COUNT(ra.review_id) >= 3
        ORDER BY avg_sbi_score DESC;"""
    cursor.execute(val)
    return cursor.fetchall()

def join_with_books(cursor):
    #does both selects in one
    val = """SELECT
        b.book_id,
        b.title,
        r.rating,
        ra.quality_score,
        ra.confidence,
        r.rating - ra.quality_score AS sbi_score
    FROM books b
    JOIN reviews r ON b.book_id = r.book_id
    JOIN review_analysis ra ON r.review_id = ra.review_id
    ORDER BY sbi_score DESC;"""
    cursor.execute(val)
    return cursor.fetchall()


def get_sql_only_recommendations(cursor, limit=10):
    cursor.execute("""
        SELECT
            b.book_id,
            b.title,
            COUNT(r.review_id) AS matching_reviews,
            AVG(r.rating) AS avg_rating
        FROM books b
        JOIN reviews r ON b.book_id = r.book_id
        WHERE r.rating >= 4
        AND LENGTH(r.review_text) BETWEEN 100 AND 2000
        AND (
            r.review_text ILIKE '%%guilty pleasure%%'
            OR r.review_text ILIKE '%%terrible writing%%'
            OR r.review_text ILIKE '%%poorly written%%'
            OR r.review_text ILIKE '%%plot holes%%'
            OR r.review_text ILIKE '%%bad writing%%'
            OR r.review_text ILIKE '%%bad but%%'
            OR r.review_text ILIKE '%%awful writing%%'
            OR r.review_text ILIKE '%%so bad it''s good%%'
            OR r.review_text ILIKE '%%hot mess%%'
            OR r.review_text ILIKE '%%laughably bad%%'
            OR r.review_text ILIKE '%%badly written%%'
            OR r.review_text ILIKE '%%despite its flaws%%'
        )
        GROUP BY b.book_id, b.title
        ORDER BY matching_reviews DESC
        LIMIT %s;
    """, (limit,))

    return cursor.fetchall()

def main():
    conn = psycopg2.connect(CONNECTION)
    cursor = conn.cursor()

    book_id = "18616975"

    print("\n--- SBI Rankings ---")
    print(aggregate_book_scores(cursor))

    print("\n--- Individual Book Analysis ---")
    print(get_book_analysis(cursor, book_id))

    print("\n--- Supporting Reviews ---")
    print(get_supporting_reviews(cursor, book_id))

    print("\n--- High Quality Books ---")
    print(get_high_quality_books(cursor))

    print("\n--- Search Results ---")
    print(search_books(cursor, "wizard"))

    print("\n--- SQL Only Recommendations ---")
    print(get_sql_only_recommendations(cursor))

    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()