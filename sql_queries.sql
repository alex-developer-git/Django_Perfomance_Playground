-- Raw SQL query from the Django project
-- View: list_with_raw_sql

SELECT author.id, author.name, COUNT(DISTINCT book.id) AS total_books
FROM core_app_author author
JOIN core_app_book book ON author.id = book.author_id
WHERE author.id IN (
    SELECT book.author_id
    FROM core_app_book book
    JOIN core_app_review review ON book.id = review.book_id
    GROUP BY book.id, book.author_id
    HAVING COUNT(review.id) > %s)
GROUP BY author.id, author.name
ORDER BY total_books DESC;