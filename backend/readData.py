import json

def read_json_file(file_path):
    with open(file_path, "r", encoding="utf-8") as input_file:
        for i, line in enumerate(input_file):
            review = json.loads(line);
            print(review.keys());
            break;

def read_json_file_books(file_path):
    output_path = "../data/sample/sample_books.json"
    count = 0
    with open(file_path, "r", encoding="utf-8") as input_file, \
        open(output_path, "w", encoding="utf-8") as output_file:
        for i, line in enumerate(input_file):
            review = json.loads(line);
            if review.get("text_reviews_count") is not None and review.get("text_reviews_count") != '0':
                count += 1
                json.dump(review, output_file)
                output_file.write("\n")
            if count >= 300:
                break;


def read_and_filter_reviews_json_file(file_path):
    #maybe also clear out books not read
    output_path = "../data/sample/sample_reviews.json"
    total_reviews = 0
    valid_reviews = 0
    missing_ids = 0
    empty_reviews = 0
    invalid_records = 0
    with open(file_path, "r", encoding="utf-8") as input_file, \
        open(output_path, "w", encoding="utf-8") as output_file:
        for i, line in enumerate(input_file):
            total_reviews += 1
            review = json.loads(line);
            review_text = review.get("review_text");
            review_stripped = review_text.strip() if review_text else "";
            review_rating = review.get("rating");
            if not review_text or review_stripped == "":
                empty_reviews += 1
                continue;
            if not review.get("user_id") or not review.get("book_id") or not review.get("review_id"):
                missing_ids += 1
                continue;
            if review_rating is None:
                invalid_records += 1
                continue;
            if review_rating < 1 or review_rating > 5:
                invalid_records += 1
                continue;
            valid_reviews += 1
            json.dump(review, output_file)
            output_file.write("\n")
            if valid_reviews >= 300:
                break;
                

    return total_reviews, valid_reviews, missing_ids, empty_reviews, invalid_records

#read_json_file("../data/goodreads_reviews_fantasy_paranormal.json/goodreads_reviews_fantasy_paranormal.json")

read_json_file_books("../data/goodreads_books_fantasy_paranormal.json/goodreads_books_fantasy_paranormal.json")
results = read_and_filter_reviews_json_file("../data/goodreads_reviews_fantasy_paranormal.json/goodreads_reviews_fantasy_paranormal.json")
print(results)

# definately needed: user_id, book_id, rating, review_text
# also has, not needed at all: 'date_added', 'date_updated', 'read_at', 'started_at'
# maybe needed, in case of someone wanting lesser popular books: 'n_votes', 'n_comments'
