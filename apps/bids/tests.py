from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from apps.organizations.models import Organization, OrganizationMember
from apps.projects.models import Project

from .models import Bid


def pdf(name="bid.pdf"):
    return SimpleUploadedFile(name, b"%PDF-1.4 test", content_type="application/pdf")


@override_settings(ALLOWED_HOSTS=["testserver"])
class BidAccessTests(TestCase):
    """Bids are only visible to members of the organization that owns the project."""

    def setUp(self):
        User = get_user_model()
        self.alice = User.objects.create_user(username="alice", email="alice@example.com", password="pw-12345!")
        self.bob = User.objects.create_user(username="bob", email="bob@example.com", password="pw-12345!")
        self.org_a = Organization.objects.create(name="Org A", slug="org-a")
        self.org_b = Organization.objects.create(name="Org B", slug="org-b")
        OrganizationMember.objects.create(user=self.alice, organization=self.org_a, role="owner")
        OrganizationMember.objects.create(user=self.bob, organization=self.org_b, role="owner")
        self.project = Project.objects.create(
            name="School renovation", client_name="City", organization=self.org_a, created_by=self.alice
        )

    def upload_as(self, user, file=None):
        self.client.force_login(user)
        return self.client.post(
            f"/bids/upload/{self.project.pk}/",
            {"contractor_name": "Acme Builders", "uploaded_file": file or pdf()},
        )

    def test_member_can_upload_view_and_delete_a_bid(self):
        self.upload_as(self.alice)
        bid = Bid.objects.get()
        self.assertEqual(bid.project, self.project)
        self.assertEqual(self.client.get(f"/bids/{bid.pk}/").status_code, 200)
        self.assertEqual(self.client.get(f"/bids/{bid.pk}/delete/").status_code, 200)
        self.client.post(f"/bids/{bid.pk}/delete/")
        self.assertFalse(Bid.objects.exists())

    def test_other_organization_cannot_upload(self):
        response = self.upload_as(self.bob)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Bid.objects.exists())

    def test_other_organization_cannot_view_or_delete(self):
        self.upload_as(self.alice)
        bid = Bid.objects.get()
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(f"/bids/{bid.pk}/").status_code, 302)
        self.client.post(f"/bids/{bid.pk}/delete/")
        self.assertTrue(Bid.objects.filter(pk=bid.pk).exists())

    def test_only_pdf_files_are_accepted(self):
        self.upload_as(self.alice, SimpleUploadedFile("bid.csv", b"a,b\n1,2\n", content_type="text/csv"))
        self.assertFalse(Bid.objects.exists())
