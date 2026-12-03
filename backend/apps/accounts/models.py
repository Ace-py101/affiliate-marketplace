
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model for the affiliate marketplace.

    Each account has exactly one marketplace role.
    """

    class Role(models.TextChoices):
        CUSTOMER = "CUSTOMER", "Customer"
        AFFILIATE = "AFFILIATE", "Affiliate"
        VENDOR = "VENDOR", "Vendor"
        ADMIN = "ADMIN", "Platform Administrator"

    email = models.EmailField(
        unique=True,
        blank=False,
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER,
        db_index=True,
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
