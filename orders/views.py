from django.shortcuts import render

# Create your views here.
from decimal import Decimal
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import transaction
from django.urls import reverse
from django.views.decorators.http import require_http_methods

import stripe

from .models import Order, OrderItem

from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from books.models import Book
from .cart import Cart


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'orders/cart.html', {'cart': cart})


@require_POST
def cart_add(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)

    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1:
        quantity = 1

    cart.add(book=book, quantity=quantity)

    return redirect('orders:cart_detail')


@require_POST
def cart_remove(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)

    cart.remove(book)

    return redirect('orders:cart_detail')


@require_POST
def cart_clear(request):
    cart = Cart(request)
    cart.clear()

    return redirect('orders:cart_detail')

@login_required
@require_http_methods(["GET", "POST"])
def checkout(request):
    cart = Cart(request)

    if len(cart) == 0:
        return redirect('orders:cart_detail')

    if request.method == 'POST':

        with transaction.atomic():

            order = Order.objects.create(
                user=request.user,
                email=request.user.email,
            )

            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    book=item['book'],
                    price=item['book'].price,
                    quantity=item['quantity'],
                )


        transaction.on_commit(
            lambda: send_order_email(order.id)
        )


        line_items = []

        for item in order.items.all():
            line_items.append({
                'price_data': {
                    'currency': 'uah',
                    'product_data': {
                        'name': item.book.title,
                    },
                    'unit_amount': int(item.price * 100),
                },
                'quantity': item.quantity,
            })

        try:
            stripe.api_key = settings.STRIPE_SECRET_KEY

            session = stripe.checkout.Session.create(
                line_items=line_items,
                mode='payment',
                success_url=request.build_absolute_uri(
                    reverse('orders:success')
                ) + '?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=request.build_absolute_uri(
                    reverse('orders:cancel')
                ),
                metadata={
                    'order_id': str(order.id),
                },
            )

            order.stripe_session_id = session.id
            order.save(update_fields=['stripe_session_id'])

            cart.clear()

            return redirect(session.url, code=303)

        except stripe.StripeError:
            order.status = 'cancelled'
            order.save(update_fields=['status'])

            return render(
                request,
                'orders/checkout_error.html'
            )

    return render(request, 'orders/checkout.html', {
        'cart': cart,
    })

def send_order_email(order_id):
    order = Order.objects.get(id=order_id)

    subject = f'Ваше замовлення №{order.id}'

    message = (
        f'Дякуємо за замовлення!\n'
        f'Номер замовлення: {order.id}\n'
        f'Сума: {order.get_total_cost()} грн\n'
        f'Статус: {order.get_status_display()}'
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [order.email],
        fail_silently=False,
    )

def payment_success(request):
        return render(request, 'orders/success.html')

def payment_cancel(request):
        return render(request, 'orders/cancel.html')