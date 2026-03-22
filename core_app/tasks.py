import csv
from celery import shared_task
from django.utils import timezone
from .models import ImportBooks, Author, Book
from django.core.mail import send_mail


@shared_task
def import_books_task(import_id: int) -> str:
    """Import books from a CSV file and send a completion email."""
    import_obj = ImportBooks.objects.get(id=import_id)
    import_obj.status = "STARTED"
    import_obj.save(update_fields=["status"])
    imported_count = 0

    try:
        with open(import_obj.file.path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file, delimiter=";")
            for row in reader:
                author, _ = Author.objects.get_or_create(name=row["author_name"].strip())
                _, created = Book.objects.get_or_create(title=row["title"].strip(), author=author, )
                if created:
                    imported_count += 1

        import_obj.status = "SUCCESS"
        import_obj.imported_count = imported_count
        import_obj.finished_at = timezone.now()
        import_obj.save(update_fields=["status", "imported_count", "finished_at"])
        send_mail(subject="Book import completed",
                  message=(
                      f"Your import task has been completed successfully.\n"
                      f"Imported books: {imported_count}"),
                  from_email=None,
                  recipient_list=[import_obj.user_email],
                  fail_silently=False, )
        return f"Imported {imported_count} books"

    except Exception as e:
        import_obj.status = "FAILURE"
        import_obj.error_message = str(e)
        import_obj.finished_at = timezone.now()
        import_obj.save(update_fields=["status", "error_message", "finished_at"])
        raise
