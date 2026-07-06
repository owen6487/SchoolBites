from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.urls import reverse
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

from .forms import (
    RegisterForm,
    LoginForm,
    PasswordResetRequestForm,
    PasswordResetCodeForm,
    SetNewPasswordForm,
)
from .models import User, PasswordResetCode



def redirect_based_on_role(user):
    """After login: admin/staff go to Django admin panel, customers go to home."""
    if user.role in ('ADMIN', 'STAFF'):
        return redirect('/admin/')
    return redirect('home')

def register_view(request):
    """
    Handles user sign-up.
    GET  → show blank registration form
    POST → validate, save user, log them in, redirect to dashboard
    """
    if request.user.is_authenticated:
        return redirect_based_on_role(request.user)

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Force role to customer (staff/admin are created via admin panel)
            user.role = 'CUSTOMER'
            user.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account was created.")
            return redirect_based_on_role(user)
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


# ─────────────────────────────────────────────
#  LOGIN
# ─────────────────────────────────────────────

def login_view(request):
    """
    Handles user login.
    GET  → show blank login form
    POST → validate credentials, log in, redirect to correct dashboard
    """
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


# ─────────────────────────────────────────────
#  LOGOUT
# ─────────────────────────────────────────────

def logout_view(request):
    """Logs the user out and redirects to login page."""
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




def password_reset_request_view(request):
 
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']

            if User.objects.filter(email=email).exists():
                # Invalidate any previous unused codes for this email
                PasswordResetCode.objects.filter(email=email, is_used=False).update(is_used=True)

                # Generate a fresh code and save it
                code = PasswordResetCode.generate_code()
                PasswordResetCode.objects.create(email=email, code=code)

                # Send the code via email
                send_mail(
                    subject="Your Password Reset Code — Food Delivery",
                    message=(
                        f"Hi,\n\n"
                        f"Your 6-digit password reset code is:\n\n"
                        f"  {code}\n\n"
                        f"This code expires in 10 minutes.\n\n"
                        f"If you did not request this, ignore this email.\n\n"
                        f"— Food Delivery Team"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=False,
                )

            # Always show success — don't reveal whether the email exists (security)
            request.session['reset_email'] = email
            messages.success(request, "If that email is registered, a code has been sent.")
            return redirect('password_reset_verify')
    else:
        form = PasswordResetRequestForm()

    return render(request, 'accounts/password_reset_request.html', {'form': form})



def password_reset_verify_view(request):
    """
    User enters the 6-digit code from the email.
    On success, mark the code as used and move to step 3.
    """
    email = request.session.get('reset_email')
    if not email:
        messages.error(request, "Session expired. Please start again.")
        return redirect('password_reset_request')

    if request.method == 'POST':
        form = PasswordResetCodeForm(request.POST)
        if form.is_valid():
            entered_code = form.cleaned_data['code']

            try:
                reset_obj = PasswordResetCode.objects.filter(
                    email=email,
                    code=entered_code,
                    is_used=False,
                ).latest('created_at')
            except PasswordResetCode.DoesNotExist:
                form.add_error('code', "Invalid code. Please check and try again.")
                return render(request, 'accounts/password_reset_verify.html', {'form': form})

            if reset_obj.is_expired():
                form.add_error('code', "This code has expired. Please request a new one.")
                return render(request, 'accounts/password_reset_verify.html', {'form': form})

            # Mark code as used and store confirmation in session
            reset_obj.is_used = True
            reset_obj.save()
            request.session['reset_verified'] = True
            return redirect('password_reset_confirm')
    else:
        form = PasswordResetCodeForm()

    return render(request, 'accounts/password_reset_verify.html', {'form': form, 'email': email})



def password_reset_confirm_view(request):
    """
    User sets their new password after verifying the code.
    """
    email = request.session.get('reset_email')
    verified = request.session.get('reset_verified', False)

    if not email or not verified:
        messages.error(request, "Session expired or code not verified. Please start again.")
        return redirect('password_reset_request')

    if request.method == 'POST':
        form = SetNewPasswordForm(request.POST)
        if form.is_valid():
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, "User not found.")
                return redirect('password_reset_request')

            user.set_password(form.cleaned_data['new_password1'])
            user.save()

            # Clean up session
            del request.session['reset_email']
            del request.session['reset_verified']

            messages.success(request, "Password changed successfully! You can now log in.")
            return redirect('login')
    else:
        form = SetNewPasswordForm()

    return render(request, 'accounts/password_reset_confirm.html', {'form': form})
