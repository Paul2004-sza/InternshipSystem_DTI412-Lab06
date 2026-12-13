"""Automated tests mirroring the Postman activity (Part 5, section 7.1)."""
from rest_framework import status
from rest_framework.test import APITestCase

from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import InternshipRequest

User = get_user_model()

PAYLOAD = {
    "company_name": "Tech Corp",
    "position": "Backend Intern",
    "start_date": "2026-06-01",
    "end_date": "2026-08-31",
}


class InternshipAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("student1", password="Passw0rd!123")
        self.list_url = reverse("internship-list-create")

    def authenticate(self):
        self.client.login(username="student1", password="Passw0rd!123")

    def test_requires_authentication(self):
        r = self.client.get(self.list_url)
        self.assertIn(r.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_get_list_empty_returns_200_and_empty_array(self):
        self.authenticate()
        r = self.client.get(self.list_url)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json(), [])

    def test_post_creates_returns_201_and_sets_student(self):
        self.authenticate()
        r = self.client.post(self.list_url, PAYLOAD, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["student_username"], "student1")
        self.assertEqual(r.json()["status"], "PENDING")

    def test_post_invalid_returns_400(self):
        self.authenticate()
        r = self.client.post(self.list_url, {"company_name": "X"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("position", r.json())

    def test_status_is_read_only_on_create(self):
        self.authenticate()
        r = self.client.post(self.list_url, {**PAYLOAD, "status": "APPROVED"}, format="json")
        self.assertEqual(r.json()["status"], "PENDING")

    def test_detail_put_patch_delete(self):
        self.authenticate()
        obj = InternshipRequest.objects.create(student=self.user, **PAYLOAD)
        url = reverse("internship-detail", args=[obj.pk])

        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)

        put = self.client.put(url, {**PAYLOAD, "company_name": "New Co", "position": "Dev"}, format="json")
        self.assertEqual(put.status_code, status.HTTP_200_OK)
        self.assertEqual(put.json()["company_name"], "New Co")

        patch = self.client.patch(url, {"position": "QA"}, format="json")
        self.assertEqual(patch.status_code, status.HTTP_200_OK)
        self.assertEqual(patch.json()["position"], "QA")

        self.assertEqual(self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_apiview_list_and_create(self):
        self.authenticate()
        url = reverse("internship-list-apiview")
        self.assertEqual(self.client.post(url, PAYLOAD, format="json").status_code, 201)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.post(url, {}, format="json").status_code, 400)
