from django.db.models import Avg, Count
from django.shortcuts import render, redirect, get_object_or_404
from .forms import LoginForm, ImportForm
from .models import Book, Author, Review, ImportBooks
import time
from django.views.decorators.http import require_POST
from django.http import HttpResponse, HttpRequest
from django.db import connection, reset_queries
from django.core.cache import cache
from .tasks import import_books_task
from .mongo_utils import books_collection


def login_view(request: HttpRequest) -> HttpResponse:
    """Handle user login and store name in cookies and age in session."""
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            age = form.cleaned_data["age"]
            response = redirect("welcome")
            response.set_cookie("username", name, 3600)
            request.session["age"] = age
            return response
    else:
        form = LoginForm()
    return render(request, "login.html", {"form": form})


def welcome_view(request: HttpRequest) -> HttpResponse:
    """Display a personalized welcome page using cookies and session data."""
    name = request.COOKIES.get("username", "guest")
    age = request.session.get("age")
    request.session["age"] = age
    if not request.COOKIES.get("username"):
        return redirect("login")
    return render(request, "welcome.html", {"name": name, "age": age})

@require_POST
def logout_view(request: HttpRequest) -> HttpResponse:
    """Clear session data and delete the username cookie."""
    response = redirect("login")
    request.session.flush()
    response.delete_cookie("username")
    return response


def compare_queries_view(request: HttpRequest) -> HttpResponse:
    """Compare query performance with and without ORM optimization."""
    reset_queries()
    start = time.perf_counter()
    books = Book.objects.all()
    for book in books:
        name = book.author.name
    end = time.perf_counter()
    time_without_optim = end - start
    qnt_queries_without = len(connection.queries)

    reset_queries()
    start = time.perf_counter()
    books = Book.objects.select_related("author")
    for book in books:
        name = book.author.name
    end = time.perf_counter()
    optimization_time = end - start
    qnt_optim_queries = len(connection.queries)
    return render(request, "compare_queries.html", {
        "time_without": time_without_optim,
        "queries_without": qnt_queries_without,
        "time_with": optimization_time,
        "queries_with": qnt_optim_queries, })


def list_books_authors_view(request: HttpRequest) -> HttpResponse:
    """Render a cached list of books with their authors."""
    cache_key = "books_list"
    books = cache.get_or_set(cache_key,
                             lambda: Book.objects.select_related("author").all(), timeout=1000)
    context = {"books": books}
    return render(request, "list_books_authors.html", context)


def list_with_comments(request: HttpRequest) -> HttpResponse:
    """Render a cached list of books with authors and reviews."""
    cache_key = "list_with_comments"
    books = cache.get_or_set(cache_key,
                             lambda: Book.objects.select_related('author').prefetch_related('reviews'),
                             timeout=1000)
    context = {"books": books}
    return render(request, "list_with_comments.html", context)


def list_with_comments_without_cache(request: HttpRequest) -> HttpResponse:
    """Render books with authors and reviews without using cache."""
    books = Book.objects.select_related('author').prefetch_related('reviews')
    context = {"books": books}
    return render(request, "list_with_comments_without_cache.html", context)


def import_books(request: HttpRequest) -> HttpResponse:
    """Upload a CSV file and start the Celery import task."""
    if request.method == "POST":
        form = ImportForm(request.POST, request.FILES)
        if form.is_valid():
            import_obj = form.save()
            task = import_books_task.delay(import_obj.id)
            import_obj.task_id = task.id
            import_obj.save(update_fields=["task_id"])
            return redirect("import_status", import_obj.id)
    else:
        form = ImportForm()
    return render(request, "import_books.html", {"form": form})


def import_status(request: HttpRequest, import_id: int) -> HttpResponse:
    """Show the current status of the import task."""
    import_obj = get_object_or_404(ImportBooks, id=import_id)
    return render(request, "import_status.html", {"import_obj": import_obj})


def list_with_annotation_aggregation(request: HttpRequest) -> HttpResponse:
    """Display aggregated statistics for authors and books."""
    authors = Author.objects.annotate(avg_rating=Avg("books__reviews__rating")).order_by("-avg_rating")
    books = Book.objects.select_related("author").annotate(quantity_of_review=Count("reviews")).order_by(
        "-quantity_of_review")
    sort_books = Book.objects.select_related("author").annotate(
        quantity_of_review=Count("reviews"),
        avg_rating=Avg("reviews__rating")
    ).order_by("-quantity_of_review", "-avg_rating")
    return render(request, "detail_page.html", {"authors": authors, "books": books, "sort_books": sort_books, })


def list_with_raw_sql(request: HttpRequest) -> HttpResponse:
    """Run a raw SQL query to find authors with highly reviewed books."""
    min_reviews = request.GET.get("min_reviews", 10)
    try:
        min_reviews = int(min_reviews)
    except ValueError:
        min_reviews = 10
    popular_authors = Author.objects.raw("""
                                         SELECT author.id, author.name, COUNT(DISTINCT book.id) AS total_books
                                         FROM core_app_author author
                                         JOIN core_app_book book ON author.id = book.author_id
                                         WHERE author.id IN (SELECT book.author_id
                                                             FROM core_app_book book
                                                             JOIN core_app_review review ON book.id = review.book_id
                                                             GROUP BY book.id, book.author_id
                                                             HAVING COUNT(review.id) > %s)
                                         GROUP BY author.id, author.name
                                         ORDER BY total_books DESC
                                         """, [min_reviews])
    return render(request, "authors_raw_sql.html",
                  {"authors": popular_authors, "min_reviews": min_reviews})


def test_index_rating(request: HttpRequest) -> HttpResponse:
    """Measure query time and show EXPLAIN output for the rating filter."""
    start = time.perf_counter()
    count = Review.objects.filter(rating__gte=9).count()
    end = time.perf_counter()
    ms = (end - start) * 1000
    explain = Review.objects.filter(rating__gte=9).explain()
    print(f"rating=1, count:{count}, time:{ms}ms.")
    print(explain)
    return HttpResponse(f"rating=1, count:{count}, time:{ms:.4f}ms<pre>{explain}</pre>")


def export_books_to_mongo(request: HttpRequest) -> HttpResponse:
    """Export books from the relational database to MongoDB."""
    books_collection.delete_many({})
    books = Book.objects.select_related("author").all()
    docs = []
    for book in books:
        docs.append({"title": book.title, "author": book.author.name, })
    start = time.perf_counter()
    if docs:
        books_collection.insert_many(docs)
    ms = (time.perf_counter() - start) * 1000
    return HttpResponse(f"Exported {len(docs)} books to MongoDB in {ms:.3f} ms")


def read_books_from_mongo(request: HttpRequest) -> HttpResponse:
    """Read books from MongoDB and measure query time."""
    start = time.perf_counter()
    books = list(books_collection.find({}, {"_id": 0}))
    ms = (time.perf_counter() - start) * 1000
    return HttpResponse(f"MongoDB read: {len(books)} books in {ms:.3f} ms")


def read_books_from_sql(request: HttpRequest) -> HttpResponse:
    """Read books from the relational database and measure query time."""
    start = time.perf_counter()
    books = list(Book.objects.select_related("author").values("title", "author__name"))
    ms = (time.perf_counter() - start) * 1000
    return HttpResponse(f"SQL read: {len(books)} books in {ms:.3f} ms")
