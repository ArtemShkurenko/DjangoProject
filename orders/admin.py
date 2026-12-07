from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('price',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'email', 'created_at', 'status')
    list_filter = ('status', 'created_at')
    search_fields = ('email', 'user__username')
    inlines = [OrderItemInline]
    readonly_fields = ('created_at', 'updated_at', 'stripe_session_id')

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)

        for obj in instances:
            if isinstance(obj, OrderItem) and obj.price is None:
                obj.price = obj.book.price
            obj.save()

        for obj in formset.deleted_objects:
            obj.delete()

        formset.save_m2m()

