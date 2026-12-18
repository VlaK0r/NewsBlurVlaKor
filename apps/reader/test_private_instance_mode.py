from unittest.mock import patch

from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from apps.reader import views
from apps.reader.forms import SignupForm


class PrivateInstanceModeTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @override_settings(PUBLIC_GUEST_LANDING_ENABLED=False)
    def test_guest_homepage_redirects_to_login(self):
        request = self.factory.get("/")
        request.user = AnonymousUser()
        request.subdomain = ""

        response = views.index(request)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("login"))

    @override_settings(ALLOW_NEW_USER_SIGNUPS=False)
    @patch("apps.reader.forms.query", return_value=[object()])
    def test_signup_form_rejects_new_accounts(self, mock_mx_query):
        form = SignupForm(
            data={
                "username": "private_instance_test_user",
                "email": "private-instance@example.com",
                "password": "test-password",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn(
            "New account registration is disabled on this server.",
            form.non_field_errors(),
        )
        mock_mx_query.assert_called_once_with("example.com", "MX")
