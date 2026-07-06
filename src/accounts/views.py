from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.urls import reverse
from django.contrib import messages

from .forms import (
    RegisterForm,
    LoginForm,
)
from .models import User



def redirect_based_on_role(user):
    """Helper to redirect users to their respective dashboards based on role."""
    if user.role == 'ADMIN':
        return redirect('admin_dashboard')
    else:
        return redirect('home')

def register_view(request):
    if request.user.is_authenticated:
        return redirect_based_on_role(request.user)

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.role = 'CUSTOMER'
            user.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account was created.")
            return redirect_based_on_role(user)
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})



def login_view(request):
    if request.user.is_authenticated:
        return redirect_based_on_role(request.user)

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect_based_on_role(user)
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})



def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')



def home_view(request):
    from food_staff.models import FoodItem
    from django.db.models import Q

    search_query = request.GET.get('q', '').strip()
    fooditems = FoodItem.objects.filter(status='Available')

    if search_query:
        fooditems = fooditems.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__icontains=search_query)
        )

    return render(request, 'food_delivery/home.html', {
        'fooditems': fooditems,
        'search_query': search_query,
    })



