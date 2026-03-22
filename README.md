# Django Performance Playground

A training Django project that demonstrates session and cookie handling, 
ORM query optimization, caching, performance analysis with django-debug-toolbar,
Celery tasks, raw SQL, indexing, and MongoDB integration.

## Features

### 1. Session and Cookie Management
- Login form where a user enters a name and age.
- The username is stored in cookies.
- The age is stored in the session.
- Personalized welcome page using cookie and session data.
- Logout button that clears both session data and cookies.
- Middleware for automatic cookie lifetime extension while the user is active.

### 2. Optimization and Performance

#### 2.1 ORM Query Optimization
- Models: `Author`, `Book`, `Review`.
- Test data generation using a management command.
- Comparison of non-optimized and optimized ORM queries.
- Usage of `select_related()` and `prefetch_related()`.
- Execution time and query count measurement.

#### 2.2 Caching
- Cached book list using Django cache.
- Redis configured as the cache backend.
- Cache invalidation on model changes.
- Middleware for page caching for anonymous users.

#### 2.3 Performance Analysis with django-debug-toolbar
- `django-debug-toolbar` integrated into the project.
- Used to inspect SQL queries and detect possible N+1 issues.

#### 2.4 Template Optimization
- Templates for rendering books, authors, and reviews.
- Optimized querysets passed into templates.

#### 2.5 Asynchronous Tasks with Celery
- Celery configured with Redis as broker/backend.
- CSV import task for books.
- Saving imported data into the database.
- Sending an email notification after task completion.
- Separate page for checking import status.

### 3. Deep Dive into ORM

#### 3.1 Annotations and Aggregations
- Average rating of books for each author.
- Review count for each book.
- Sorting books by review count and average rating.

#### 3.2 Raw SQL
- Raw SQL query for selecting authors whose books have more than a given number of reviews.
- Parameterized query to reduce SQL injection risk.

#### 3.3 Indexing
- Query performance test for filtering reviews by rating.
- Query plan inspection using `explain()`.

#### 3.4 NoSQL
- MongoDB integration using `pymongo`.
- Exporting books from SQL to MongoDB.
- Reading books from MongoDB and comparing read speed with SQL.

## Project Structure

- `manage.py` — Django project entry point
- `config/` — project settings
- `core_app/` or app directory — main application logic
- `templates/` — HTML templates
- `sql_queries.sql` — raw SQL queries used in the project

## Installation

### 1. Clone the repository
```bash
git clone <your-repository-url>
cd Django_Perfomance_Playground