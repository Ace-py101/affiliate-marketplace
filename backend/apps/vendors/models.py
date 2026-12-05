import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class VendorProfile(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        SUSPENDED = "SUSPENDED", "Suspended"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="vendor_profile",
    )

    business_name = models.CharField(max_length=255)
    contact_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=30)
    website = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )

    approved_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()

        if self.user_id and self.user.role != self.user.Role.VENDOR:
            raise ValidationError({
                "user": "A vendor profile can only belong to a VENDOR account."
            })

        if self.status == self.Status.APPROVED and not self.approved_at:
            raise ValidationError({
                "approved_at": "An approval timestamp is required for approved vendors."
            })

    def __str__(self):
        return self.business_name