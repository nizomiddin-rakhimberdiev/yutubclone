from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

PASSWORD = "Str0ng-pass-123"


class AuthTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {"username": "ali", "email": "ali@example.com", "password1": PASSWORD, "password2": PASSWORD},
        )
        self.assertRedirects(response, reverse("accounts:profile"))
        self.assertTrue(User.objects.filter(username="ali").exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), User.objects.get().pk)

    def test_signup_rejects_duplicate_email(self):
        User.objects.create_user("vali", "ali@example.com", PASSWORD)
        response = self.client.post(
            reverse("accounts:signup"),
            {"username": "ali", "email": "ALI@example.com", "password1": PASSWORD, "password2": PASSWORD},
        )
        self.assertIn("email", response.context["form"].errors)

    def test_signup_rejects_password_mismatch(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {"username": "ali", "email": "a@example.com", "password1": PASSWORD, "password2": "boshqa"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_login_and_logout(self):
        User.objects.create_user("ali", "ali@example.com", PASSWORD)
        response = self.client.post(reverse("accounts:login"), {"username": "ali", "password": PASSWORD})
        self.assertRedirects(response, reverse("videos:home"))
        self.assertIn("_auth_user_id", self.client.session)

        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("videos:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_wrong_password(self):
        User.objects.create_user("ali", "ali@example.com", PASSWORD)
        response = self.client.post(reverse("accounts:login"), {"username": "ali", "password": "xato"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_respects_next(self):
        User.objects.create_user("ali", "ali@example.com", PASSWORD)
        upload = reverse("videos:upload")
        response = self.client.post(
            f"{reverse('accounts:login')}?next={upload}",
            {"username": "ali", "password": PASSWORD, "next": upload},
        )
        self.assertRedirects(response, upload, fetch_redirect_response=False)

    def test_profile_requires_login(self):
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)

    def test_profile_page(self):
        User.objects.create_user("ali", "ali@example.com", PASSWORD)
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.get(reverse("accounts:profile"))
        self.assertContains(response, "ali@example.com")
        self.assertContains(response, reverse("channels:create"))
