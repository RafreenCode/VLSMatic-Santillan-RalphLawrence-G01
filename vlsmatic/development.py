"""Development-server bootstrap shared by direct and PowerShell launches."""

import json
import os
import sys


def prepare_development_server():
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.core.management.base import CommandError

    from .runtime import SELECTION_ENV

    runtime = settings.RUNTIME
    if runtime.production:
        raise CommandError("Use Gunicorn to serve production; runserver is development-only.")
    os.environ[SELECTION_ENV] = json.dumps(runtime.metadata)
    if os.environ.get("RUN_MAIN") == "true":
        return
    print(runtime.message, flush=True)
    try:
        django.setup()
        if runtime.active_mode == "local":
            print("[VLSMatic] Applying local database migrations...", flush=True)
            call_command("migrate", interactive=False, verbosity=0)
        else:
            from django.db import connection

            connection.ensure_connection()
            connection.close()
    except Exception:
        # Do not include a driver exception: it can contain database credentials.
        print("[VLSMatic] Database initialization failed. Check configuration and restart.", file=sys.stderr)
        raise SystemExit(1) from None
