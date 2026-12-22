"""Runtime configuration and migration smoke tests."""

from io import StringIO
from unittest.mock import patch

import environ
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase

from ytnp_proj.env_loader import get_required_secret_key


class RuntimeConfigurationTests(TestCase):
    """Verify environment configuration, SQLite test isolation, and migrations."""

    def test_test_mode_uses_sqlite_and_test_env(self) -> None:
        self.assertTrue(settings.IS_TEST_MODE)
        self.assertEqual(settings.DATABASES["default"]["ENGINE"], "django.db.backends.sqlite3")
        self.assertEqual(settings.SECRET_KEY, "test-secret-key")

    def test_localization_defaults_to_french_paris(self) -> None:
        self.assertEqual(settings.LANGUAGE_CODE, "fr")
        self.assertEqual(settings.TIME_ZONE, "Europe/Paris")

    def test_missing_secret_key_raises_improperly_configured(self) -> None:
        env = environ.Env()
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(environ.ImproperlyConfigured):
                get_required_secret_key(env)

    def test_empty_secret_key_raises_improperly_configured(self) -> None:
        env = environ.Env()
        with patch.dict("os.environ", {"SECRET_KEY": "   "}, clear=True):
            with self.assertRaises(environ.ImproperlyConfigured):
                get_required_secret_key(env)

    def test_no_pending_migrations(self) -> None:
        stdout = StringIO()
        call_command("makemigrations", check=True, dry_run=True, stdout=stdout)
