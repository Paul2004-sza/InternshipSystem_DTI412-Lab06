"""Automated tests: Lab 06 CRUD + Advanced Challenges A, B, C + error handling."""
from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .exceptions import api_exception_handler
from .models import InternshipRequest, StudentProfile

User = get_user_model()

PAYLOAD = {
    "company_name": "Tech Corp",
    "position": "Backend Intern",
    "start_date": "2026-06-01",
    "end_date": "2026-08-31",
}


class BaseAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            "student1", email="student1@example.com", password="Passw0rd!123"
        )
        self.profile = StudentProfile.objects.create(
            user=self.user, student_id="65000001", gpa="3.25", major="DT"
        )
        self.list_url = reverse("internship-request-list")
        self.client.login(username="student1", password="Passw0rd!123")

    def make(self, **overrides):
        data = {
            "student": self.profile,
            "company_name": "Tech Corp",
            "position": "Intern",
            "start_date": date(2026, 6, 1),
            "end_date": date(2026, 8, 31),
            **overrides,
        }
        return InternshipRequest.objects.create(**data)

    def detail_url(self, obj):
        return reverse("internship-request-detail", args=[obj.pk])


class CrudTests(BaseAPITest):
    """Part 5 / section 7.1 Postman activity, automated."""

    def test_list_empty(self):
        r = self.client.get(self.list_url)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json(), [])

    def test_create_returns_201_and_pending(self):
        r = self.client.post(self.list_url, PAYLOAD, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["status"], "PENDING")

    def test_status_is_read_only_on_create(self):
        r = self.client.post(self.list_url, {**PAYLOAD, "status": "APPROVED"}, format="json")
        self.assertEqual(r.json()["status"], "PENDING")

    def test_detail_put_patch_delete(self):
        obj = self.make()
        url = self.detail_url(obj)
        self.assertEqual(self.client.get(url).status_code, 200)
        put = self.client.put(url, {**PAYLOAD, "company_name": "New Co"}, format="json")
        self.assertEqual(put.status_code, 200)
        self.assertEqual(put.json()["company_name"], "New Co")
        patch_r = self.client.patch(url, {"position": "QA"}, format="json")
        self.assertEqual(patch_r.json()["position"], "QA")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_apiview_list_and_create(self):
        url = reverse("internship-list-apiview")
        self.assertEqual(self.client.post(url, PAYLOAD, format="json").status_code, 201)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.post(url, {}, format="json").status_code, 400)


class ChallengeANestedStudentTests(BaseAPITest):
    def test_student_detail_is_nested(self):
        self.make()
        item = self.client.get(self.list_url).json()[0]
        self.assertEqual(item["student"], self.profile.pk)
        self.assertEqual(item["student_detail"]["student_id"], "65000001")
        self.assertEqual(item["student_detail"]["email"], "student1@example.com")

    def test_student_cannot_be_overridden_by_client(self):
        other = User.objects.create_user("other", password="Passw0rd!123")
        r = self.client.post(self.list_url, {**PAYLOAD, "student": StudentProfile.objects.create(
            user=other, student_id="65000002", gpa="3.00", major="DT").pk}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["student"], self.profile.pk)

    def test_list_uses_constant_number_of_queries(self):
        for i in range(5):
            self.make(company_name=f"Co {i}")
        # session + user + one joined query for items+students (no N+1)
        with self.assertNumQueries(3):
            self.client.get(self.list_url)


class ChallengeBFilterTests(BaseAPITest):
    def setUp(self):
        super().setUp()
        self.pending = self.make(company_name="P")
        self.approved = self.make(company_name="A", status="APPROVED")
        self.rejected = self.make(company_name="R", status="REJECTED")

    def names(self, query):
        r = self.client.get(self.list_url + query)
        self.assertEqual(r.status_code, 200, r.content)
        return [i["company_name"] for i in r.json()]

    def test_no_filter_returns_all(self):
        self.assertEqual(self.names(""), ["P", "A", "R"])

    def test_filter_approved(self):
        self.assertEqual(self.names("?status=APPROVED"), ["A"])

    def test_filter_is_case_insensitive_and_trimmed(self):
        self.assertEqual(self.names("?status=approved"), ["A"])
        self.assertEqual(self.names("?status=%20Rejected%20"), ["R"])

    def test_blank_status_is_ignored(self):
        self.assertEqual(self.names("?status="), ["P", "A", "R"])

    def test_no_matches_returns_empty_array(self):
        InternshipRequest.objects.filter(status="REJECTED").delete()
        self.assertEqual(self.names("?status=REJECTED"), [])

    def test_invalid_status_returns_400_with_helpful_message(self):
        r = self.client.get(self.list_url + "?status=banana")
        self.assertEqual(r.status_code, 400)
        err = r.json()["error"]
        self.assertEqual(err["code"], "validation_error")
        self.assertIn("APPROVED", err["details"]["status"][0])


class ChallengeCDateValidationTests(BaseAPITest):
    def post(self, start, end):
        return self.client.post(
            self.list_url, {**PAYLOAD, "start_date": start, "end_date": end}, format="json"
        )

    def test_start_before_end_is_valid(self):
        self.assertEqual(self.post("2026-06-01", "2026-06-02").status_code, 201)

    def test_start_equal_end_is_rejected(self):
        r = self.post("2026-06-01", "2026-06-01")
        self.assertEqual(r.status_code, 400)
        self.assertIn("end_date", r.json()["error"]["details"])

    def test_start_after_end_is_rejected(self):
        self.assertEqual(self.post("2026-09-01", "2026-06-01").status_code, 400)

    def test_put_validates_dates(self):
        obj = self.make()
        r = self.client.put(
            self.detail_url(obj),
            {**PAYLOAD, "start_date": "2026-09-01", "end_date": "2026-08-01"},
            format="json",
        )
        self.assertEqual(r.status_code, 400)

    def test_patch_only_end_date_checked_against_stored_start(self):
        obj = self.make()  # 2026-06-01 .. 2026-08-31
        r = self.client.patch(self.detail_url(obj), {"end_date": "2026-05-01"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("end_date", r.json()["error"]["details"])

    def test_patch_only_start_date_checked_against_stored_end(self):
        obj = self.make()
        r = self.client.patch(self.detail_url(obj), {"start_date": "2026-12-01"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("start_date", r.json()["error"]["details"])

    def test_patch_unrelated_field_still_works(self):
        obj = self.make()
        r = self.client.patch(self.detail_url(obj), {"position": "QA"}, format="json")
        self.assertEqual(r.status_code, 200)


class ErrorHandlingTests(BaseAPITest):
    def assert_envelope(self, response, status_code, code):
        self.assertEqual(response.status_code, status_code)
        err = response.json()["error"]
        self.assertEqual(err["status_code"], status_code)
        self.assertEqual(err["code"], code)
        self.assertTrue(err["message"])
        return err

    def test_validation_error_envelope(self):
        r = self.client.post(self.list_url, {"company_name": "X"}, format="json")
        err = self.assert_envelope(r, 400, "validation_error")
        self.assertIn("position", err["details"])

    def test_not_found_envelope(self):
        r = self.client.get(reverse("internship-request-detail", args=[9999]))
        self.assert_envelope(r, 404, "not_found")

    def test_method_not_allowed_envelope(self):
        r = self.client.delete(self.list_url)
        self.assert_envelope(r, 405, "method_not_allowed")

    def test_malformed_json_returns_400_envelope(self):
        r = self.client.post(self.list_url, "{bad json", content_type="application/json")
        self.assert_envelope(r, 400, "bad_request")

    def test_unauthenticated_envelope(self):
        self.client.logout()
        r = self.client.get(self.list_url)
        self.assertIn(r.status_code, (401, 403))
        self.assertIn("error", r.json())

    def test_integrity_error_becomes_409(self):
        with self.assertLogs("internships.exceptions", level="WARNING"):
            response = api_exception_handler(IntegrityError("duplicate"), {})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["error"]["code"], "conflict")

    def test_unexpected_exception_becomes_safe_500(self):
        with self.assertLogs("internships.exceptions", level="ERROR"):
            response = api_exception_handler(RuntimeError("secret db password"), {})
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("secret", str(response.data))

    def test_500_from_a_real_request_is_json(self):
        self.client.raise_request_exception = False
        with patch("internships.views.base_queryset", side_effect=RuntimeError("boom")):
            with self.assertLogs("internships.exceptions", level="ERROR"):
                r = self.client.get(self.list_url)
        self.assert_envelope(r, 500, "server_error")


class Lab07Tests(BaseAPITest):
    def login_admin(self):
        User.objects.create_user("boss", password="Passw0rd!123", role="ADMIN", is_staff=True)
        self.client.login(username="boss", password="Passw0rd!123")

    def test_api_root_lists_router_endpoints(self):
        data = self.client.get("/api/v1/").json()
        self.assertEqual(set(data), {"students", "requests"})

    def test_admin_creates_for_a_student(self):
        self.login_admin()
        missing = self.client.post(self.list_url, PAYLOAD, format="json")
        self.assertEqual(missing.status_code, 400)
        r = self.client.post(self.list_url, {**PAYLOAD, "student": self.profile.pk}, format="json")
        self.assertEqual(r.status_code, 201)

    def test_approve_and_reject(self):
        obj = self.make()
        self.login_admin()
        for action, expected in (("approve", "APPROVED"), ("reject", "REJECTED")):
            r = self.client.post(f"{self.list_url}{obj.pk}/{action}/")
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json()["data"]["status"], expected)

    def test_student_cannot_approve(self):
        obj = self.make()
        r = self.client.post(f"{self.list_url}{obj.pk}/approve/")
        self.assertEqual(r.status_code, 403)

    def test_low_gpa_is_rejected(self):
        user = User.objects.create_user("low", password="Passw0rd!123")
        r = self.client.post(
            "/api/v1/students/",
            {"user": user.pk, "student_id": "65000009", "gpa": "1.99", "major": "DT"},
            format="json",
        )
        self.assertEqual(r.status_code, 400)
        self.assertIn("gpa", r.json()["error"]["details"])