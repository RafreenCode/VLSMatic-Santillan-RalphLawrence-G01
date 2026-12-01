"""Static validation settings that never provide a runnable database.

This module exists for environments that cannot load a PostgreSQL driver. The
application, development server, tests, and production all use settings.py.
Production requires PostgreSQL; SQLite is available only for development.
"""

from .settings import *  # noqa: F403


DATABASES = {"default": {"ENGINE": "django.db.backends.dummy"}}
