import io
import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock, patch

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import OperationalError
from django.test import SimpleTestCase, TestCase, override_settings

from accounts.models import GroupMembership, User, WorkspaceGroup
from network_projects.models import CalculationRun, NetworkProject
from vlsmatic.development import prepare_development_server
from vlsmatic.runtime import SELECTION_ENV, probe_database, resolve_runtime


class RuntimeSelectionTests(SimpleTestCase):
    def setUp(self):
        self.environ = {
            "DEPLOYMENT_ENV": "development", "APP_ENV": "auto",
            "DATABASE_URL": "postgresql://test:private-password@db.example.com:5432/test",
        }
        self.probe = Mock()

    def resolve(self, **kwargs):
        return resolve_runtime(Path("/workspace"), self.environ, probe=self.probe, **kwargs)

    def test_auto_uses_authenticated_remote_connection(self):
        runtime = self.resolve(command="runserver")
        self.probe.assert_called_once()
        self.assertEqual(runtime.active_mode, "remote")
        self.assertEqual(runtime.database["OPTIONS"]["connect_timeout"], 5)

    def test_auto_falls_back_for_refusal_timeout_or_missing_driver(self):
        for error in (ConnectionRefusedError("private details"), TimeoutError(), ImportError()):
            with self.subTest(error=type(error).__name__):
                self.probe.side_effect = error
                runtime = self.resolve(command="runserver")
                self.assertEqual(runtime.active_mode, "local")
                self.assertEqual(runtime.database["ENGINE"], "django.db.backends.sqlite3")
                self.assertNotIn("private", runtime.message)
                self.assertNotIn("db.example.com", json.dumps(runtime.metadata))

    def test_auto_without_url_or_with_wrong_backend_uses_local(self):
        for url in ("", "sqlite:///unexpected.sqlite3", "not-a-database-url"):
            with self.subTest(url=url):
                self.environ["DATABASE_URL"] = url
                self.assertEqual(self.resolve().active_mode, "local")
        self.probe.assert_not_called()

    def test_explicit_modes_never_probe_or_fall_back(self):
        self.environ["APP_ENV"] = "local"
        self.assertEqual(self.resolve().active_mode, "local")
        self.environ["APP_ENV"] = "remote"
        self.assertEqual(self.resolve().active_mode, "remote")
        self.probe.assert_not_called()
        del self.environ["DATABASE_URL"]
        with self.assertRaisesMessage(ValueError, "DATABASE_URL is required"):
            self.resolve()

    def test_tests_and_data_commands_require_explicit_mode(self):
        for command in ("test", "migrate", "makemigrations", "seed_demo", "flush"):
            with self.subTest(command=command), self.assertRaisesMessage(ValueError, "explicitly"):
                self.resolve(command=command)
        self.probe.assert_not_called()

    def test_reloader_keeps_local_choice_without_remote_retry(self):
        self.environ.update({
            "RUN_MAIN": "true",
            SELECTION_ENV: json.dumps({"requested_mode": "auto", "active_mode": "local", "reason": "private"}),
        })
        runtime = self.resolve(command="runserver")
        self.assertEqual(runtime.active_mode, "local")
        self.assertNotIn("private", runtime.message)
        self.probe.assert_not_called()
        self.environ.pop("RUN_MAIN")
        self.assertEqual(self.resolve(command="runserver").active_mode, "remote")
        self.probe.assert_called_once()

    def test_reloader_keeps_remote_choice_without_probe(self):
        self.environ.update({
            "RUN_MAIN": "true",
            SELECTION_ENV: json.dumps({"requested_mode": "auto", "active_mode": "remote"}),
        })
        self.assertEqual(self.resolve(command="runserver").active_mode, "remote")
        self.probe.assert_not_called()

    def test_transaction_pooler_disables_prepared_statements(self):
        self.environ.update(APP_ENV="remote", DATABASE_URL="postgresql://test:secret@db.example.com:6543/test")
        self.assertIsNone(self.resolve().database["OPTIONS"]["prepare_threshold"])

    def test_production_and_render_reject_local_or_auto_even_with_inherited_selection(self):
        for deployment in ({"DEPLOYMENT_ENV": "production"}, {"RENDER": "true"}):
            for mode in ("local", "auto"):
                with self.subTest(deployment=deployment, mode=mode):
                    environ = {**self.environ, **deployment, "APP_ENV": mode}
                    with self.assertRaisesMessage(ValueError, "Production requires APP_ENV=remote"):
                        resolve_runtime(Path("/workspace"), environ, probe=self.probe)
        self.probe.assert_not_called()

    def test_production_rejects_non_postgres_local_host_and_no_ssl(self):
        self.environ.update(DEPLOYMENT_ENV="production", APP_ENV="remote")
        for url in ("sqlite:///local.sqlite3", "postgresql://test:secret@localhost:5432/test?sslmode=require",
                    "postgresql://test:secret@db.example.com:5432/test"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                self.environ["DATABASE_URL"] = url
                self.resolve()

    @patch("psycopg.connect")
    def test_probe_checks_query_and_connection_timeout(self, connect):
        self.environ["APP_ENV"] = "remote"
        probe_database(self.resolve().database)
        self.assertEqual(connect.call_args.kwargs["connect_timeout"], 5)
        cursor = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.execute.assert_called_once_with("SELECT 1")


class SettingsEnvironmentTests(SimpleTestCase):
    def settings_process(self, **changes):
        environ = {
            **os.environ,
            "DEPLOYMENT_ENV": "production", "APP_ENV": "remote", "RENDER": "false",
            "DJANGO_SECRET_KEY": "production-test-only-key-with-more-than-fifty-characters-327",
            "DATABASE_URL": "postgresql://test:private-password@db.example.com:5432/test",
            "DATABASE_SSL_REQUIRE": "true", "DEBUG": "false", "LOCAL_HTTP": "false",
            "SECURE_SSL_REDIRECT": "true", "SECURE_HSTS_SECONDS": "31536000",
            "ALLOWED_HOSTS": "vlsmatic.example.com", "CSRF_TRUSTED_ORIGINS": "https://vlsmatic.example.com",
            "PROFILE_PHOTO_STORAGE": "supabase", "SUPABASE_URL": "https://test.supabase.co",
            "SUPABASE_SECRET_KEY": "private-storage-key", **changes,
        }
        return subprocess.run(
            [sys.executable, "-c", "from vlsmatic import settings as s; print(s.LOCAL_HTTP, s.ACTIVE_DATABASE_MODE, s.PROFILE_PHOTO_STORAGE)"],
            cwd=settings.BASE_DIR, env=environ, capture_output=True, text=True,
        )

    def test_valid_production_settings_load_without_connecting(self):
        result = self.settings_process()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "False remote supabase")

    def test_process_local_http_overrides_dotenv(self):
        result = self.settings_process(DEPLOYMENT_ENV="development", APP_ENV="local")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("False local"))

    def test_production_rejects_insecure_settings_without_exposing_secrets(self):
        cases = (
            {"DEBUG": "true"}, {"LOCAL_HTTP": "true"}, {"SECURE_SSL_REDIRECT": "false"},
            {"DJANGO_SECRET_KEY": "short"}, {"ALLOWED_HOSTS": "*"},
            {"ALLOWED_HOSTS": ""}, {"CSRF_TRUSTED_ORIGINS": "http://vlsmatic.example.com"},
            {"CSRF_TRUSTED_ORIGINS": "https://unlisted.example.com"},
            {"PROFILE_PHOTO_STORAGE": "local"}, {"SUPABASE_SECRET_KEY": ""},
        )
        for changes in cases:
            with self.subTest(changes=changes):
                result = self.settings_process(**changes)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("private-password", result.stderr)
                self.assertNotIn("private-storage-key", result.stderr)

    def test_automatic_local_mode_also_uses_local_photos(self):
        result = self.settings_process(
            DEPLOYMENT_ENV="development", APP_ENV="auto", DATABASE_URL="",
            PROFILE_PHOTO_STORAGE="supabase", LOCAL_HTTP="true",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "True local local")


class DevelopmentBootstrapTests(SimpleTestCase):
    def setUp(self):
        self.runtime = resolve_runtime(Path("/workspace"), {"APP_ENV": "local"})

    @patch("django.setup")
    @patch("django.core.management.call_command")
    def test_local_startup_initializes_schema_and_pins_reloader(self, call, setup):
        with override_settings(RUNTIME=self.runtime), patch.dict(os.environ, {"RUN_MAIN": "false"}), patch("sys.stdout", io.StringIO()):
            prepare_development_server()
            self.assertEqual(json.loads(os.environ[SELECTION_ENV])["active_mode"], "local")
        call.assert_called_once_with("migrate", interactive=False, verbosity=0)

    @patch("django.setup")
    @patch("django.core.management.call_command", side_effect=OperationalError("private credentials"))
    def test_failed_local_initialization_stops_without_driver_details(self, call, setup):
        output = io.StringIO()
        with override_settings(RUNTIME=self.runtime), patch.dict(os.environ, {"RUN_MAIN": "false"}), patch("sys.stderr", output), patch("sys.stdout", io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                prepare_development_server()
        self.assertEqual(error.exception.code, 1)
        self.assertNotIn("private credentials", output.getvalue())

    @patch("django.core.management.call_command")
    def test_reloader_does_not_repeat_migrations(self, call):
        with override_settings(RUNTIME=self.runtime), patch.dict(os.environ, {"RUN_MAIN": "true"}):
            prepare_development_server()
        call.assert_not_called()


@override_settings(SECURE_SSL_REDIRECT=False)
class HealthAndRuntimeTests(TestCase):
    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_internal_http_health_probe_checks_database_instead_of_redirecting(self):
        self.assertEqual(self.client.get("/health/").status_code, 200)
        self.assertEqual(self.client.get("/login/").status_code, 301)

    def test_health_is_public_and_uncached(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertIn("no-store", response.headers["Cache-Control"])

    @patch("vlsmatic.views.connection")
    def test_database_outage_returns_sanitized_503(self, connection):
        connection.cursor.side_effect = OperationalError("private database URL")
        with self.assertLogs("vlsmatic.views", level="ERROR") as logs:
            response = self.client.get("/health/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable"})
        self.assertNotIn("private", str(logs.output))
        self.assertNotIn("private", response.content.decode())

    def test_runtime_metadata_contains_only_allowlisted_fields(self):
        response = self.client.get("/login/")
        self.assertContains(response, 'id="vlsmatic-runtime"')
        self.assertContains(response, "js/runtime-mode.js")
        self.assertEqual(set(response.context["runtime_metadata"]), {
            "requested_mode", "active_mode", "database", "reason",
        })
        self.assertNotIn("DATABASE_URL", response.context["runtime_metadata"])


class DemoSeedTests(TestCase):
    def seed(self):
        call_command("seed_demo", stdout=io.StringIO())

    def test_seeds_both_roles_and_a_persisted_plan_idempotently(self):
        self.seed()
        student = User.objects.get(username="demo_student")
        admin = User.objects.get(username="demo_admin")
        self.assertEqual(student.role, User.Role.USER)
        self.assertEqual(admin.role, User.Role.ADMIN)
        self.assertFalse(admin.is_superuser)
        self.assertFalse(admin.is_staff)
        self.assertTrue(self.client.login(username="demo_student", password="Student-Demo-327!"))
        self.assertTrue(self.client.login(username="demo_admin", password="Admin-Demo-327!"))
        project = NetworkProject.objects.get(owner=student)
        run_id = project.calculation_run.pk
        self.assertEqual(project.calculation_run.allocations.count(), 3)
        self.seed()
        self.assertEqual((User.objects.count(), WorkspaceGroup.objects.count(), GroupMembership.objects.count()), (2, 1, 1))
        self.assertEqual(CalculationRun.objects.get(project=project).pk, run_id)

    def test_repeated_seed_preserves_edited_plan(self):
        self.seed()
        project = NetworkProject.objects.get(name="PD4 Campus Network")
        project.description = "User-edited description"
        project.save()
        self.seed()
        project.refresh_from_db()
        self.assertEqual(project.description, "User-edited description")

    def test_existing_account_collision_rolls_back_without_resetting_password(self):
        existing = User.objects.create_user("demo_admin", "real@example.com", "Private-Account-327!")
        with self.assertRaises(CommandError):
            self.seed()
        self.assertFalse(User.objects.filter(username="demo_student").exists())
        existing.refresh_from_db()
        self.assertTrue(existing.check_password("Private-Account-327!"))
        self.assertEqual(existing.email, "real@example.com")

    def test_existing_group_collision_rolls_back_accounts(self):
        owner = User.objects.create_user("existing_owner", "owner@example.com", "Private-Account-327!")
        WorkspaceGroup.objects.create(name="PD4 Demonstration Group", created_by=owner)
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(NetworkProject.objects.count(), 0)
