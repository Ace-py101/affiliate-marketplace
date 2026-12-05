
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.vendors.models import VendorProfile


def _require_admin(actor):
    """Ensure that the action is performed by an authenticated administrator."""

    if (
        not getattr(actor, "is_authenticated", False)
        or getattr(actor, "role", None) != User.Role.ADMIN
    ):
        raise ValidationError(
            "Only authenticated platform administrators can perform this action."
        )


@transaction.atomic
def create_vendor_profile(
    *,
    user,
    business_name,
    contact_name,
    phone,
    website=None,
    description=None,
):
    """Create a vendor profile for a VENDOR account."""

    if not getattr(user, "is_authenticated", False):
        raise ValidationError(
            "An authenticated user is required to create a vendor profile."
        )

    if getattr(user, "role", None) != User.Role.VENDOR:
        raise ValidationError(
            "Only accounts with the VENDOR role can create vendor profiles."
        )

    profile = VendorProfile(
        user=user,
        business_name=business_name,
        contact_name=contact_name,
        phone=phone,
        website=website,
        description=description,
    )

    profile.full_clean()
    profile.save()

    return profile


@transaction.atomic
def _change_vendor_status(*, profile_id, actor, new_status):
    """Apply an authorised and valid vendor status transition."""

    _require_admin(actor)

    profile = (
        VendorProfile.objects
        .select_for_update()
        .get(pk=profile_id)
    )

    allowed_transitions = {
        VendorProfile.Status.PENDING: {
            VendorProfile.Status.APPROVED,
            VendorProfile.Status.REJECTED,
        },
        VendorProfile.Status.APPROVED: {
            VendorProfile.Status.SUSPENDED,
        },
        VendorProfile.Status.SUSPENDED: {
            VendorProfile.Status.APPROVED,
        },
        VendorProfile.Status.REJECTED: set(),
    }

    if new_status not in allowed_transitions[profile.status]:
        raise ValidationError(
            f"Cannot change vendor status from "
            f"{profile.status} to {new_status}."
        )

    profile.status = new_status

    if new_status == VendorProfile.Status.APPROVED:
        if profile.approved_at is None:
            profile.approved_at = timezone.now()

    profile.full_clean()
    profile.save(
        update_fields=[
            "status",
            "approved_at",
            "updated_at",
        ]
    )

    return profile


def approve_vendor(*, profile_id, actor):
    """Approve a pending vendor or reinstate a suspended vendor."""

    return _change_vendor_status(
        profile_id=profile_id,
        actor=actor,
        new_status=VendorProfile.Status.APPROVED,
    )


def reject_vendor(*, profile_id, actor):
    """Reject a pending vendor application."""

    return _change_vendor_status(
        profile_id=profile_id,
        actor=actor,
        new_status=VendorProfile.Status.REJECTED,
    )


def suspend_vendor(*, profile_id, actor):
    """Suspend an approved vendor without erasing approval history."""

    return _change_vendor_status(
        profile_id=profile_id,
        actor=actor,
        new_status=VendorProfile.Status.SUSPENDED,
    )


def reinstate_vendor(*, profile_id, actor):
    """Reinstate a suspended vendor, retaining the original approval time."""

    return _change_vendor_status(
        profile_id=profile_id,
        actor=actor,
        new_status=VendorProfile.Status.APPROVED,
    )
