from django.db.models import Count, Q

from .models import Book, Category


def get_available_books():
    return Book.objects.filter(stock__gt=0)


def get_expensive_books():
    return Book.objects.filter(price__gte=1000)


def search_books(query):
    return Book.objects.filter(
        Q(title__icontains=query) |
        Q(author__icontains=query)
    )


def get_categories_with_books_count():
    return Category.objects.annotate(
        books_count=Count('books')
    )


def get_books_by_category(category_slug):
    return Book.objects.filter(
        category__slug=category_slug
    )
