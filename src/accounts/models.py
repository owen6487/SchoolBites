from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
import random
import string


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        CUSTOMER = "CUSTOMER", "Customer"
        STAFF = "STAFF", "Staff"

    role = models.CharField(max_length=50, choices=Role.choices, default=Role.CUSTOMER)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class PasswordResetCode(models.Model):
    """Stores a 6-digit numeric code for password reset, tied to a user email."""
    email = models.EmailField()
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_expired(self):
        """Code expires after 10 minutes."""
        return timezone.now() > self.created_at + timezone.timedelta(minutes=10)

    @classmethod
    def generate_code(cls):
        """Generate a secure 6-digit numeric code."""
        return ''.join(random.choices(string.digits, k=6))

    def __str__(self):
        return f"Reset code for {self.email} ({'used' if self.is_used else 'active'})"
