from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache
from .models import Book


@receiver(post_save, sender=Book)
def clear_books_cache_on_save(sender, instance: Book, **kwargs) -> None:
    """Clear the books cache after saving a book."""
    cache.delete("books_list")


@receiver(post_delete, sender=Book)
def clear_books_cache_on_delete(sender, instance: Book, **kwargs) -> None:
    """Clear the books cache after deleting a book."""
    cache.delete("books_list")
