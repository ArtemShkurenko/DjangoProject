from django.shortcuts import render
from .forms import BookForm
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin

# Create your views here.
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.urls import reverse_lazy
from django.db.models import Q

from .models import Book


class BookListView(ListView):
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 6

    def get_queryset(self):
        queryset = Book.objects.select_related('category').all()

        search = self.request.GET.get('q')

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(author__icontains=search)
            )

        category = self.request.GET.get('category')

        if category:
            queryset = queryset.filter(
                category__slug=category
            )

        return queryset

    def get_context_data(self, **kwargs):
        from .models import Category

        context = super().get_context_data(**kwargs)

        context['categories'] = Category.objects.all()

        return context

class BookDetailView(DetailView):
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'


class BookCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView):
    model = Book
    form_class = BookForm
    template_name = 'books/book_form.html'
    success_url = reverse_lazy('books:book_list')

    permission_required = 'books.add_book'


class BookUpdateView(LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView):
    model = Book
    form_class = BookForm
    template_name = 'books/book_form.html'
    success_url = reverse_lazy('books:book_list')

    permission_required = 'books.change_book'

class BookDeleteView(LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView):
    model = Book
    template_name = 'books/book_confirm_delete.html'
    success_url = reverse_lazy('books:book_list')

    permission_required = 'books.delete_book'