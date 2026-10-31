from django.contrib import admin
from .models import Book, Category

# Register your models here.
class BookInline(admin.StackedInline):
    model = Book
    extra = 1

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'price', 'stock', 'category')
    list_filter = ('category','author')
    search_fields = ('title', 'author')
    ordering = ('title',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id','name', 'slug')
    search_fields = ('name', 'slug')
    inlines = [BookInline]