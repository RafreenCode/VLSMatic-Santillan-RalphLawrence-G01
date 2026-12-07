#!/usr/bin/env bash
set -euo pipefail

python -m pip install -r requirements.txt
python manage.py check --deploy --fail-level WARNING
python manage.py collectstatic --noinput
python manage.py migrate --noinput

# Enable once for a new demonstration database, then turn it off in Render.
if [[ "${SEED_DEMO:-false}" == "true" ]]; then
  python manage.py seed_demo
fi
