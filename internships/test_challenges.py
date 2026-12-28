"""Lab 07 advanced challenges."""
from .models import InternshipRequest, StudentProfile
from .tests import PAYLOAD, BaseAPITest, User

PASSWORD = "Passw0rd!123"


class ChallengeTests(BaseAPITest):
    def login(self, username, role, **extra):
        user = User.objects.create_user(username, password=PASSWORD, role=role, **extra)
        self.client.login(username=username, password=PASSWORD)
        return user

    def url(self, obj):
        return f"{self.list_url}{obj.pk}/"

    # Challenge A
    def test_admin_creates_profile_and_request_together(self):
        self.login("boss", "ADMIN", is_staff=True)
        new = User.objects.create_user("new", password=PASSWORD)
        detail = {"user": new.pk, "student_id": "65000010", "gpa": "3.00", "major": "DT"}
        r = self.client.post(self.list_url, {**PAYLOAD, "student_detail": detail}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()["student_detail"]["student_id"], "65000010")

    def test_student_without_profile_creates_one(self):
        self.login("fresh", "STUDENT")
        detail = {"student_id": "65000011", "gpa": "3.00", "major": "DT"}
        r = self.client.post(self.list_url, {**PAYLOAD, "student_detail": detail}, format="json")
        self.assertEqual(r.status_code, 201, r.content)

    def test_nested_update(self):
        obj = self.make()
        r = self.client.patch(self.url(obj), {"student_detail": {"major": "CS"}}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.major, "CS")

    def test_nested_errors_change_nothing(self):
        obj = self.make()
        r = self.client.patch(
            self.url(obj),
            {"company_name": "X", "student_detail": {"gpa": "1.00"}}, format="json")
        self.assertEqual(r.status_code, 400)
        obj.refresh_from_db()
        self.assertEqual(obj.company_name, "Tech Corp")

    # Challenge B
    def test_search_and_status_together(self):
        self.make(company_name="TechCorp", status="APPROVED")
        self.make(company_name="TechCorp")
        self.make(company_name="Other", status="APPROVED")
        r = self.client.get(self.list_url + "?search=techcorp&status=APPROVED")
        self.assertEqual([i["company_name"] for i in r.json()], ["TechCorp"])

    # Challenge C
    def test_other_student_is_read_only(self):
        obj = self.make()
        other = self.login("other", "STUDENT")
        StudentProfile.objects.create(user=other, student_id="65000012", gpa="3.00", major="DT")
        self.assertEqual(self.client.get(self.url(obj)).status_code, 200)
        for response in (
            self.client.patch(self.url(obj), {"position": "X"}, format="json"),
            self.client.delete(self.url(obj)),
            self.client.patch(f"/api/v1/students/{self.profile.pk}/", {"major": "X"}, format="json"),
        ):
            self.assertEqual(response.status_code, 403)
        self.assertTrue(InternshipRequest.objects.filter(pk=obj.pk).exists())

    def test_supervisor_reads_and_approves_but_cannot_create(self):
        obj = self.make()
        self.login("sup", "SUPERVISOR")
        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(self.client.post(self.list_url, PAYLOAD, format="json").status_code, 403)
        self.assertEqual(self.client.post(self.url(obj) + "approve/").status_code, 200)

    def test_student_cannot_create_profile_for_someone_else(self):
        other = User.objects.create_user("other2", password=PASSWORD)
        r = self.client.post(
            "/api/v1/students/",
            {"user": other.pk, "student_id": "65000013", "gpa": "3.00", "major": "DT"},
            format="json")
        self.assertEqual(r.status_code, 403)