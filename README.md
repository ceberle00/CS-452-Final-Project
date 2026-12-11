
# So Bad It's Good
### A Goodreads Review Analyzer

**Author:** Camille Eberle
**Course:** CS 452 — Final Project

---

## Project Summary

It was meant to be a book recommendation service, using Goodreads reviews to help distinguish the difference between an enjoyable book and a good book, specifically to identify books that are “so bad they’re good.” I used two approaches: SQL-based keyword filtering and AI-based analysis of review text, comparing perceived writing quality with the numerical ratings provided by Goodreads users. While I did not complete the full recommendation service, I developed a working pipeline for identifying and ranking potential recommendations.

### Technologies Used

- Python
- PostgreSQL
- SQL
- JEV AI API
- Goodreads Academic Dataset

## Demo

[Watch the project demo, or actually PLEASE don't](images/demo.mp4)

---

## System Design

### System Architecture

![System Architecture](images/system_architecture.png)

### Entity Relationship Diagram

![Database ERD](images/diagram.png)

---

## What I Learned.

### Efficient Use of AI

At first I assumed using AI would be the best way to analyze the reviews, as I couldn’t think of another way to figure out if the person actually liked the book but thought the quality was bad. However, it was actually better to use SQL to reduce the number of API calls and their costs.

### Scraping Laws vs. Terms of Service

Before this project, I knew that scraping was a complicated issue, but in preparation for this project, I had to do a lot more research into the practice. Through my research, I found out that the legality of scraping depends on what information you are collecting, how you access it, and how you intend to use it. Even when scraping publicly available information is legal, websites may have terms of service that prohibit it, and violating those terms can result in an account being banned or other consequences. Because of these complications, I decided against scraping Goodreads myself and instead used an existing dataset published for academic research, attached here: https://cseweb.ucsd.edu/~jmcauley/datasets/goodreads.html 

### AI Classification

I learned how important it is to provide specific instructions and criteria when asking AI to classify data. I had to distinguish between enjoyment of a book and perceived writing quality, since those are often treated as the same thing.

---

## AI Integration

Yes, I used it for the analysis portion, having it rate selected reviews in terms of quality of the work. The AI (JEV-AI) rated each review based on criteria I selected from a scale of one to five. I then compared the AI-generated quality score with the numerical rating already provided by the Goodreads user, using a formula I made up, SBI Score = Goodreads Rating - AI Score. The further the score was from zero, the greater the difference between the reviewer's rating and their perceived writing quality of the book. A high positive score indicated that the reviewer likely enjoyed the book despite considering it poorly written, whereas a negative score indicated that the reviewer may have appreciated the writing quality without particularly enjoying the book.

## Use of AI During Development

AI was helpful in dividing up what I wanted to do into manageable chunks, I frequently gave it vague ideas I had and let it come up with a step-by-step list of tasks I needed to accomplish. I tried to do most of the actual coding myself, so I could learn some things, but also it did help me with writing tests, debugging code, and analyzing the output. I also used AI to help organize and refine the documentation for my project, including it giving me a rough draft for the diagrams I included

---

## Personal Motivation

This is a very indulgent project, most of its interest to me is because of the kind of books I enjoy reading and how different people can have different standards for their ratings. I’m in a book club where we specifically read bad books, which isn’t a category Goodreads will recommend to their users. I know people like reading ‘trash’ occasionally, and was curious on if, even though the ratings don’t give any insight on if a user found a five star book well written or not, the reviews would have that info. Considering I didn’t get it fully implemented, I would like to still work on it and get it more accurate, add categories and factors I didn’t have time to do, such as by date or genre.


## Technical Considerations

Because there was a lot of data to cover, I had to run it a decent amount of times, so while I didn’t have any specific failsafes, I did make sure to store the AI reviews and scores in a table, so that I could access them later and wouldn’t spend more money on the API tokens when I didn’t need to. Similarly, the original dataset also contained millions of reviews, so analyzing every review with AI would be expensive and time-consuming. To address this, I used SQL to select potentially relevant reviews before sending them to the AI for further analysis.

---

## Future Improvements

- Improve recommendation accuracy
- Add genre filtering
- Add publication date filtering
- Expand book classification categories
- Complete the recommendation service

## Resources

- [Goodreads Academic Dataset](https://github.com/MengtingWan/goodreads)

