"""Resolve a database once, before Django creates any connections."""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

import dj_database_url


EXPLICIT_DATABASE_COMMANDS = {
    "test", "migrate", "makemigrations", "flush", "loaddata", "dumpdata", "seed_demo",
}
SELECTION_ENV = "VLSMATIC_RUNSERVER_SELECTION"


def env_bool(environ, name, default=False):
    return environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Runtime:
    requested_mode: str
    active_mode: str
    reason: str
    database: dict
    production: bool

    @property
    def metadata(self):
        # This is the complete allowlist for terminal/browser diagnostics.
        return {
            "requested_mode": self.requested_mode,
            "active_mode": self.active_mode,
            "database": "SQLite" if self.active_mode == "local" else "PostgreSQL",
            "reason": self.reason,
        }

    @property
    def message(self):
        data = self.metadata
        message = (
            f"[VLSMatic] Requested: {self.requested_mode.upper()} | "
            f"Active: {self.active_mode.upper()} | Database: {data['database']}"
        )
        return f"{message} | Reason: {self.reason}" if self.reason else message


def postgres_config(environ):
    url = environ.get("DATABASE_URL", "").strip()
    if not url:
        raise ValueError("DATABASE_URL is required in remote mode.")
    try:
        database = dj_database_url.parse(
            url,
            conn_max_age=0,
            conn_health_checks=True,
            ssl_require=env_bool(environ, "DATABASE_SSL_REQUIRE"),
        )
    except (ValueError, KeyError):
        raise ValueError("DATABASE_URL must be a valid PostgreSQL URL.") from None
    if database["ENGINE"] != "django.db.backends.postgresql":
        raise ValueError("Remote mode requires a PostgreSQL DATABASE_URL.")
    database.setdefault("OPTIONS", {})["connect_timeout"] = 5
    if str(database.get("PORT")) == "6543":
        database["OPTIONS"]["prepare_threshold"] = None
    return database


def probe_database(database):
    import psycopg

    params = {
        key: database[value]
        for key, value in {
            "dbname": "NAME", "user": "USER", "password": "PASSWORD",
            "host": "HOST", "port": "PORT",
        }.items()
        if database.get(value) not in (None, "")
    }
    params.update(database.get("OPTIONS", {}))
    params["connect_timeout"] = 5
    try:
        # Authentication and a real query must work; an open TCP port is insufficient.
        with psycopg.connect(**params, autocommit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
    except psycopg.Error:
        raise ConnectionError("remote connection unavailable") from None


def resolve_runtime(base_dir: Path, environ=None, *, command=None, probe=None):
    environ = os.environ if environ is None else environ
    deployment = environ.get("DEPLOYMENT_ENV", "development").strip().lower()
    if deployment not in {"development", "production"}:
        raise ValueError("DEPLOYMENT_ENV must be 'development' or 'production'.")
    production = deployment == "production" or env_bool(environ, "RENDER")
    requested = environ.get("APP_ENV", "remote" if production else "auto").strip().lower()
    if requested not in {"auto", "local", "remote"}:
        raise ValueError("APP_ENV must be 'auto', 'local', or 'remote'.")
    if production and requested != "remote":
        raise ValueError("Production requires APP_ENV=remote; local fallback is development-only.")
    if requested == "auto" and command in EXPLICIT_DATABASE_COMMANDS:
        raise ValueError(f"Set APP_ENV=local or APP_ENV=remote explicitly before running {command}.")

    active, reason = requested, ""
    # Only the runserver child inherits the parent's choice. Production and other
    # commands cannot consume a development-server selection.
    if not production and command == "runserver" and environ.get("RUN_MAIN") == "true":
        try:
            inherited = json.loads(environ.get(SELECTION_ENV, "{}"))
        except (TypeError, ValueError):
            inherited = {}
        if not isinstance(inherited, dict):
            inherited = {}
        if inherited.get("requested_mode") == requested and inherited.get("active_mode") in {"local", "remote"}:
            active = inherited["active_mode"]
            reason = "remote connection unavailable" if requested == "auto" and active == "local" else ""

    database = None
    if active != "local":
        if active == "auto":
            try:
                database = postgres_config(environ)
                (probe or probe_database)(database)
            except (ValueError, ImportError, OSError):
                active, reason = "local", "remote connection unavailable"
            else:
                active = "remote"
        else:
            database = postgres_config(environ)
    if active == "local":
        database = {"ENGINE": "django.db.backends.sqlite3", "NAME": base_dir / "local.sqlite3"}
    if production:
        if database.get("HOST", "").lower() in {"", "localhost", "127.0.0.1", "::1"}:
            raise ValueError("Production requires a hosted PostgreSQL database.")
        if database.get("OPTIONS", {}).get("sslmode") not in {"require", "verify-ca", "verify-full"}:
            raise ValueError("Production PostgreSQL requires SSL; set DATABASE_SSL_REQUIRE=True.")
    return Runtime(requested, active, reason, database, production)


def validate_production(*, runtime, secret_key, debug, local_http, hosts, origins,
                        photo_storage, supabase_url, supabase_key, ssl_redirect):
    if not runtime.production:
        return
    if debug or local_http or not ssl_redirect:
        raise ValueError("Production requires DEBUG=False, LOCAL_HTTP=False, and SECURE_SSL_REDIRECT=True.")
    if not secret_key or len(secret_key) < 50 or secret_key.startswith("django-insecure-"):
        raise ValueError("Production requires a unique DJANGO_SECRET_KEY of at least 50 characters.")
    if not hosts or any("*" in host or "://" in host or host.startswith(".") for host in hosts):
        raise ValueError("Set ALLOWED_HOSTS to explicit deployment hostnames in production.")
    if not origins or any(not origin.startswith("https://") or "*" in origin for origin in origins):
        raise ValueError("Set CSRF_TRUSTED_ORIGINS to explicit HTTPS deployment origins.")
    for origin in origins:
        parsed = urlsplit(origin)
        if parsed.hostname not in hosts or parsed.path not in {"", "/"} or parsed.query or parsed.fragment or parsed.username:
            raise ValueError("Production CSRF origins must match ALLOWED_HOSTS and contain no path or credentials.")
    if photo_storage != "supabase" or not supabase_url.startswith("https://") or not supabase_key:
        raise ValueError("Production requires Supabase profile-photo storage and its server-side credentials.")
