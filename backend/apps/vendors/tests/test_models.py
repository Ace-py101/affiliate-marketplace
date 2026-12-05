from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from apps.accounts.models import User
from apps.vendors.models import VendorProfile


class VendorProfileModelTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            username="test_vendor",
            email="vendor@example.com",
            password="TestPassword123!",
            role=User.Role.VENDOR,
        )

    def test_new_vendor_profile_defaults_to_pending(self):
        profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name="Test Business",
            contact_name="Test Contact",
            phone="+2348000000000",
        )

        self.assertEqual(profile.status, VendorProfile.Status.PENDING)
        self.assertEqual(profile.user, self.vendor_user)

    def test_non_vendor_account_fails_validation(self):
        customer = User.objects.create_user(
            username="test_customer",
            email="customer@example.com",
            password="TestPassword123!",
            role=User.Role.CUSTOMER,
        )

        profile = VendorProfile(
            user=customer,
            business_name="Invalid Business",
            contact_name="Test Contact",
            phone="+2348000000000",
        )

        with self.assertRaises(ValidationError):
            profile.full_clean()

    def test_approved_vendor_requires_approval_timestamp(self):
        profile = VendorProfile(
            user=self.vendor_user,
            business_name="Test Business",
            contact_name="Test Contact",
            phone="+2348000000000",
            status=VendorProfile.Status.APPROVED,
        )

        with self.assertRaises(ValidationError):
            profile.full_clean()

    def test_approved_vendor_accepts_approval_timestamp(self):
        profile = VendorProfile(
            user=self.vendor_user,
            business_name="Test Business",
            contact_name="Test Contact",
            phone="+2348000000000",
            status=VendorProfile.Status.APPROVED,
            approved_at=timezone.now(),
        )

        profile.full_clean()

    def test_vendor_user_cannot_be_deleted(self):
        VendorProfile.objects.create(
            user=self.vendor_user,
            business_name="Test Business",
            contact_name="Test Contact",
            phone="+2348000000000",
        )

        with self.assertRaises(ProtectedError):
            self.vendor_user.delete()