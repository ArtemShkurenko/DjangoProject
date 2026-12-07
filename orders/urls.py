from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('cart/', views.cart_detail, name='cart_detail'),

    path('cart/add/<int:book_id>/', views.cart_add, name='cart_add'),

    path('cart/remove/<int:book_id>/', views.cart_remove, name='cart_remove'),

    path('cart/clear/', views.cart_clear, name='cart_clear'),

    path('checkout/', views.checkout, name='checkout'),

    path('success/', views.payment_success, name='success'),

    path('cancel/', views.payment_cancel, name='cancel'),

]