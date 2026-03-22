from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Author(models.Model):
    """Represents a book author."""
    name = models.CharField(max_length=44, unique=True)

    def __str__(self) -> str:
        """Return the author name."""
        return self.name


class Book(models.Model):
    """Represents a book written by an author."""
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=55, unique=True)

    def __str__(self) -> str:
        """Return the book title."""
        return self.title


class Review(models.Model):
    """Represents a review for a book with a rating."""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reviews")
    comment = models.TextField()
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)],
                                              db_index=True)

    def __str__(self) -> str:
        """Return a short review description."""
        return f"Review for {self.book.title}"


class ImportBooks(models.Model):
    """Stores CSV import task metadata and status."""
    file = models.FileField(upload_to="imports/")
    user_email = models.EmailField()
    task_id = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=200, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    imported_count = models.PositiveIntegerField(default=0)
    error_message = models.CharField(max_length=255, blank=True)

    def __str__(self) -> str:
        """Return a short description of the import task."""
        return f"ImportBooks({self.user_email}, {self.status})"
