from .views import (login_view, welcome_view, logout_view, compare_queries_view,
                    list_books_authors_view, list_with_comments, list_with_comments_without_cache, import_books,
                    import_status, list_with_annotation_aggregation, list_with_raw_sql, test_index_rating,
                    export_books_to_mongo, read_books_from_mongo, read_books_from_sql)
from django.urls import path

urlpatterns = [
    path("login/", login_view, name="login"),
    path("welcome/", welcome_view, name="welcome"),
    path("logout/", logout_view, name="logout"),
    path("compare_queries/", compare_queries_view, name="compare_queries"),
    path("list_books_authors/", list_books_authors_view, name="list_books_authors"),
    path("list_with_comments/", list_with_comments, name="list_with_comments"),
    path("list_with_comments_without_cache/", list_with_comments_without_cache,
         name="list_with_comments_without_cache"),
    path("import_books/", import_books, name="import_books"),
    path("import_status/<int:import_id>/", import_status, name="import_status"),
    path("detail_page/", list_with_annotation_aggregation, name="list_with_annotation_aggregation"),
    path("authors_raw_sql/", list_with_raw_sql, name="authors_raw_sql"),
    path("test_index_rating/", test_index_rating, name="test_index_rating"),
    path("mongo/export-books/", export_books_to_mongo, name="export_books_to_mongo"),
    path("mongo/read-books/", read_books_from_mongo, name="read_books_from_mongo"),
    path("sql/read-books/", read_books_from_sql, name="read_books_from_sql"),
]
