from django.test import Client
from django.urls import reverse

from netra.testutils import NetraTestCase


class PublicPageTests(NetraTestCase):
    def test_home_and_how_it_works_render(self):
        for name in ("pages:home", "pages:how_it_works"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_home_uses_base_template_inheritance(self):
        self.assertTemplateUsed(self.client.get(reverse("pages:home")), "base.html")

    def test_custom_404_page(self):
        r = self.client.get("/definitely/not/here/")
        self.assertEqual(r.status_code, 404)
        self.assertTemplateUsed(r, "errors/404.html")

    def test_403_page_for_missing_permission(self):
        self.login(self.doctor)
        r = self.client.get(reverse("patients:add"))
        self.assertTemplateUsed(r, "errors/403.html")

    def test_csrf_failure_uses_friendly_page(self):
        r = Client(enforce_csrf_checks=True).post(
            reverse("accounts:login"), {"username": "worker", "password": self.password}
        )
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "CSRF", status_code=403)


class SiteAndAccessRequestTests(NetraTestCase):
    data = {"name": "Asha Kumari", "email": "asha@example.org", "organisation": "PHC Rampur", "role": "worker"}

    def test_all_public_pages_render(self):
        for name in ("product", "evidence", "security", "about", "request_access"):
            self.assertEqual(self.client.get(reverse(f"pages:{name}")).status_code, 200, name)

    def test_request_is_saved_and_redirects_without_creating_a_user(self):
        from django.contrib.auth.models import User
        from .models import AccessRequest

        users = User.objects.count()
        r = self.client.post(reverse("pages:request_access"), self.data)
        self.assertRedirects(r, reverse("pages:request_access") + "?sent=1")
        self.assertEqual(AccessRequest.objects.get().status, "new")
        self.assertEqual(User.objects.count(), users)

    def test_duplicate_pending_request_is_rejected(self):
        self.client.post(reverse("pages:request_access"), self.data)
        r = self.client.post(reverse("pages:request_access"), self.data)
        self.assertContains(r, "already waiting")
