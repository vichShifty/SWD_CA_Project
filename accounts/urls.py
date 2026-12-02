
from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views


urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),

    path(
        'login/',
        views.user_login,
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(next_page='home'),
        name='logout'
    ),

    path(
        'seller-application/',
        views.seller_application,
        name='seller_application'
    ),

    path(
        'security/2fa/setup/',
        views.setup_2fa,
        name='setup_2fa'
    ),

    path(
        'security/2fa/verify/',
        views.verify_2fa,
        name='verify_2fa'
    ),
]
