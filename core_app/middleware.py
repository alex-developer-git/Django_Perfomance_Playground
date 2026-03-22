from django.core.cache import cache
from django.http import HttpResponse
from typing import Callable
COOKIE_AGE = 1800


class ExtendedCookieMiddleware:
    """Extend the username cookie lifetime for active users."""

    def __init__(self, get_response: Callable):
        """Store the next middleware or view callable."""
        self.get_response = get_response

    def __call__(self, request) -> HttpResponse:
        """Refresh the username cookie if it exists in the request."""
        response = self.get_response(request)
        username = request.COOKIES.get("username")
        if username:
            response.set_cookie("username", username, max_age=COOKIE_AGE)
        return response


class CachedBooksListForUnauthenticated:
    """Cache the books list page for unauthenticated users."""

    def __init__(self, get_response: Callable):
        """Store the next middleware or view callable."""
        self.get_response = get_response

    def __call__(self, request) -> HttpResponse:
        """Return cached page content or save the response to cache."""
        if not request.user.is_authenticated and request.path == "/list_books_authors/":
            cache_key = "page_cache:list_books_authors"
            cached_response = cache.get(cache_key)
            if cached_response:
                print("PAGE CACHE HIT")
                return HttpResponse(cached_response)
        response = self.get_response(request)
        if not request.user.is_authenticated and request.path == "/list_books_authors/":
            if response.status_code == 200:
                print("SAVE PAGE CACHE")
                cache.set("page_cache:list_books_authors", response.content, timeout=1000)
        return response
