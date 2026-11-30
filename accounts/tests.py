from django.contrib.auth.models import User
from django.urls import reverse

from netra.testutils import NetraTestCase


class AuthTests(NetraTestCase):
    def test_login_success_redirects_to_dashboard(self):
        r = self.client.post(reverse("accounts:login"), {"username": "worker", "password": self.password})
        self.assertRedirects(r, reverse("screening:dashboard"))

    def test_login_wrong_password_shows_error(self):
        r = self.client.post(reverse("accounts:login"), {"username": "worker", "password": "nope"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Please enter a correct")

    def test_login_ignores_external_next_url(self):
        r = self.client.post(
            reverse("accounts:login") + "?next=https://evil.example/",
            {"username": "worker", "password": self.password},
        )
        self.assertRedirects(r, reverse("screening:dashboard"))

    def test_logout_requires_post(self):
        self.login(self.worker)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        r = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(r, reverse("pages:home"))

    def test_protected_page_redirects_anonymous_to_login(self):
        r = self.client.get(reverse("screening:dashboard"))
        self.assertRedirects(r, f"{reverse('accounts:login')}?next={reverse('screening:dashboard')}")


class RolePermissionTests(NetraTestCase):
    def test_health_worker_cannot_create_accounts(self):
        self.login(self.worker)
        self.assertEqual(self.client.get(reverse("accounts:register")).status_code, 403)

    def test_superuser_can_create_doctor_account(self):
        admin = User.objects.create_superuser("boss", password=self.password)
        self.login(admin)
        r = self.client.post(reverse("accounts:register"), {
            "username": "newdoc", "first_name": "Asha", "last_name": "K", "role": "Doctor",
            "password1": "Str0ng-pass-99", "password2": "Str0ng-pass-99",
        })
        self.assertRedirects(r, reverse("accounts:register"))
        self.assertTrue(User.objects.get(username="newdoc").groups.filter(name="Doctor").exists())

    def test_roles_have_expected_permissions(self):
        self.assertTrue(self.worker.has_perm("patients.add_patient"))
        self.assertFalse(self.worker.has_perm("screening.add_review"))
        self.assertTrue(self.doctor.has_perm("screening.add_review"))
        self.assertFalse(self.doctor.has_perm("patients.add_patient"))


class SessionAndCookieTests(NetraTestCase):
    def test_village_is_remembered_in_session(self):
        self.login(self.worker)
        self.client.post(reverse("accounts:set_village"), {"village": self.village.pk})
        self.assertEqual(self.client.session["village_id"], self.village.pk)

    def test_text_size_cookie_is_set_and_used(self):
        r = self.client.post(reverse("accounts:set_text_size"), {"size": "large"})
        self.assertEqual(r.cookies["text_size"].value, "large")
        page = self.client.get(reverse("pages:home"))
        self.assertContains(page, "text-large")
