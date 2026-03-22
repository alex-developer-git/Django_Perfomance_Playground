from django.core.management.base import BaseCommand
from core_app.models import Author, Book, Review
from faker import Faker
import random

fake = Faker()


class Command(BaseCommand):
    """Seed the database with fake authors, books, and reviews."""
    help = "Fill database with fake data"

    def handle(self, *args: tuple, **kwargs: dict) -> None:
        """Create test data for Author, Book, and Review models."""
        Review.objects.all().delete()
        Book.objects.all().delete()
        Author.objects.all().delete()
        authors_count = 50
        books_count = 200
        authors = []
        books = []

        for _ in range(authors_count):
            author = Author.objects.create(name=fake.unique.name())
            authors.append(author)

        for _ in range(books_count):
            book = Book.objects.create(author=random.choice(authors),title=fake.unique.sentence(nb_words=4))
            books.append(book)

        popular_books = random.sample(books, 20)

        for book in books:
            if book in popular_books:
                reviews_for_book = random.randint(11, 20)
            else:
                reviews_for_book = random.randint(0, 5)

            for _ in range(reviews_for_book):
                Review.objects.create(book=book,comment=fake.text(max_nb_chars=120),rating=random.randint(1, 10))
        self.stdout.write(self.style.SUCCESS("Database seeded successfully"))