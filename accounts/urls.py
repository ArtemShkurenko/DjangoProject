from django.urls import path
from django.contrib.auth import views as auth_views

from .views import register_view
from .forms import LoginForm


app_name = 'accounts'

urlpatterns = [
    path(
        'register/',
        register_view,
        name='register'
    ),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html',
            authentication_form=LoginForm
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(
            next_page='books:book_list'
        ),
        name='logout'
    ),
]