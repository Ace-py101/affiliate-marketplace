from django.core.exceptions import ValidationError
from django.test import TestCase

from django.contrib.auth.models import AnonymousUser

from apps.accounts.models import User
from apps.vendors.models import VendorProfile
from apps.vendors.services import (
    approve_vendor,
    create_vendor_profile,
    reject_vendor,
    reinstate_vendor,
    suspend_vendor,
)


class VendorServiceTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            username="service_vendor",
            email="service_vendor@example.com",
            password="TestPassword123!",
            role=User.Role.VENDOR,
        )

        self.admin_user = User.objects.create_user(
            username="service_admin",
            email="service_admin@example.com",
            password="TestPassword123!",
            role=User.Role.ADMIN,
        )

        self.customer_user = User.objects.create_user(
            username="service_customer",
            email="service_customer@example.com",
            password="TestPassword123!",
            role=User.Role.CUSTOMER,
        )

        self.profile = create_vendor_profile(
            user=self.vendor_user,
            business_name="Service Test Business",
            contact_name="Service Test Contact",
            phone="+2348000000000",
        )

    def test_vendor_profile_creation(self):
        self.assertEqual(
            self.profile.status,
            VendorProfile.Status.PENDING,
        )

    def test_non_vendor_cannot_create_vendor_profile(self):
        with self.assertRaises(ValidationError):
            create_vendor_profile(
                user=self.customer_user,
                business_name="Invalid Business",
                contact_name="Invalid Contact",
                phone="+2348000000000",
            )

    def test_admin_can_approve_vendor(self):
        profile = approve_vendor(
            profile_id=self.profile.pk,
            actor=self.admin_user,
        )

        self.assertEqual(profile.status, VendorProfile.Status.APPROVED)
        self.assertIsNotNone(profile.approved_at)

    def test_non_admin_cannot_approve_vendor(self):
        with self.assertRaises(ValidationError):
            approve_vendor(
                profile_id=self.profile.pk,
                actor=self.vendor_user,
            )

    def test_admin_can_reject_pending_vendor(self):
        profile = reject_vendor(
            profile_id=self.profile.pk,
            actor=self.admin_user,
        )

        self.assertEqual(profile.status, VendorProfile.Status.REJECTED)

    def test_admin_can_suspend_approved_vendor(self):
        approve_vendor(
            profile_id=self.profile.pk,
            actor=self.admin_user,
        )

        profile = suspend_vendor(
            profile_id=self.profile.pk,
            actor=self.admin_user,
        )

        self.assertEqual(profile.status, VendorProfile.Status.SUSPENDED)

    def test_reinstatement_preserves_original_approval_timestamp(self):
        profile = approve_vendor(
            profile_id=self.profile.pk,
            actor=self.admin_user,
        )

        original_approval_time = profile.approved_at

        suspend_vendor(
            profile_id=profile.pk,
            actor=self.admin_user,
        )

        reinstated = reinstate_vendor(
            profile_id=profile.pk,
            actor=self.admin_user,
        )

        self.assertEqual(reinstated.status, VendorProfile.Status.APPROVED)
        self.assertEqual(reinstated.approved_at, original_approval_time)

    def test_rejected_vendor_cannot_be_approved(self):
        reject_vendor(
            profile_id=self.profile.pk,
            actor=self.admin_user,
        )

        with self.assertRaises(ValidationError):
            approve_vendor(
                profile_id=self.profile.pk,
                actor=self.admin_user,
            )

    def test_pending_vendor_cannot_be_suspended(self):
        with self.assertRaises(ValidationError):
            suspend_vendor(
                profile_id=self.profile.pk,
                actor=self.admin_user,
            )

    def test_unauthenticated_user_cannot_create_vendor_profile(self):
        with self.assertRaises(ValidationError):
            create_vendor_profile(
                user=AnonymousUser(),
                business_name="Invalid Business",
                contact_name="Invalid Contact",
                phone="+2348000000000",
            )