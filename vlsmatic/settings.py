"""Django settings for VLSMatic."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from .runtime import resolve_runtime, validate_production


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

RUNTIME = resolve_runtime(BASE_DIR, command=sys.argv[1] if len(sys.argv) > 1 else None)
APP_ENV = RUNTIME.requested_mode
ACTIVE_DATABASE_MODE = RUNTIME.active_mode
IS_LOCAL = ACTIVE_DATABASE_MODE == "local"
IS_PRODUCTION = RUNTIME.production


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "django-insecure-local-development-only" if IS_LOCAL else None)
if not SECRET_KEY:
    raise ValueError("DJANGO_SECRET_KEY is required in remote mode.")
# Remote PostgreSQL can still be used from the local HTTP development server.
# This explicit switch prevents inherited production variables from forcing
# secure-only cookies onto http://127.0.0.1.
LOCAL_HTTP = env_bool("LOCAL_HTTP", not IS_PRODUCTION)
DEBUG = env_bool("DEBUG")
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "" if IS_PRODUCTION else "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY") or os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
SUPABASE_PROFILE_BUCKET = os.getenv("SUPABASE_PROFILE_BUCKET", "profile-photos")
PROFILE_PHOTO_STORAGE = os.getenv(
    "PROFILE_PHOTO_STORAGE", "local" if IS_LOCAL else "supabase"
).strip().lower()
# Offline database modes must also make profile editing work offline.
if IS_LOCAL:
    PROFILE_PHOTO_STORAGE = "local"
if PROFILE_PHOTO_STORAGE not in {"local", "supabase"}:
    raise ValueError("PROFILE_PHOTO_STORAGE must be either 'local' or 'supabase'.")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts.apps.AccountsConfig",
    "dashboard.apps.DashboardConfig",
    "network_projects.apps.NetworkProjectsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "vlsmatic.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "vlsmatic.context_processors.static_asset_version",
                "vlsmatic.context_processors.runtime_mode",
            ],
        },
    },
]

WSGI_APPLICATION = "vlsmatic.wsgi.application"

DATABASES = {"default": RUNTIME.database}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "dashboard:home"
LOGOUT_REDIRECT_URL = "accounts:login"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Manila"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
WHITENOISE_MAX_AGE = 0 if DEBUG else 31536000
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = not LOCAL_HTTP
CSRF_COOKIE_SECURE = not LOCAL_HTTP
SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", not LOCAL_HTTP)
# Render's internal HTTP probe must execute the query, rather than succeed on
# an HTTPS redirect while the database is unavailable.
SECURE_REDIRECT_EXEMPT = [r"^health/$"]
SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "0" if LOCAL_HTTP else "31536000"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = not LOCAL_HTTP
SECURE_HSTS_PRELOAD = not LOCAL_HTTP
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True

validate_production(
    runtime=RUNTIME, secret_key=SECRET_KEY, debug=DEBUG, local_http=LOCAL_HTTP,
    hosts=ALLOWED_HOSTS, origins=CSRF_TRUSTED_ORIGINS,
    photo_storage=PROFILE_PHOTO_STORAGE, supabase_url=SUPABASE_URL,
    supabase_key=SUPABASE_SECRET_KEY, ssl_redirect=SECURE_SSL_REDIRECT,
)
