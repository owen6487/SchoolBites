from django.urls import path
from . import views

urlpatterns = [
    # Home
    path('', views.home_view, name='home'),

    # Auth
    path('accounts/register/', views.register_view, name='register'),
    path('accounts/login/',    views.login_view,    name='login'),
    path('accounts/logout/',   views.logout_view,   name='logout'),

    # Password reset (3-step: email → code → new password)
    path('accounts/password-reset/',         views.password_reset_request_view, name='password_reset_request'),
    path('accounts/password-reset/verify/',  views.password_reset_verify_view,  name='password_reset_verify'),
    path('accounts/password-reset/confirm/', views.password_reset_confirm_view, name='password_reset_confirm'),
]
