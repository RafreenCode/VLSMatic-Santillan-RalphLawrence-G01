# VLSMatic

VLSMatic is an explainable and visual IPv4 subnet-planning system developed for CSIT327 – Information Management 2. The project uses full-stack Django: Django provides the backend, authentication, authorization, and server-rendered frontend through Django templates.

## Current project scope

The PD4 milestone retains the Account Feature, saved VLSM planning, the existing address visualization, administrator tools, and PD3 hardening. Deployment targets Render with Supabase PostgreSQL.

**Deployment Link: pending Render provisioning and public HTTPS verification.** Do not submit a guessed service URL. The repository includes the production configuration; hosting is complete only after the assigned URL passes the checks below.

The Final SRS remains deferred until its template is available. The PD2/PD3 reports in `docs/` are not the Final SRS. The required final artifact will be `docs/VLSMatic-Santillan-RalphLawrence-G01-SRS.pdf`, with the deployment and repository links on its cover.

### Core feature: VLSM project planning

- Create, view, update, and delete user-owned network projects
- Add, edit, and delete named subnet requirements with validated host counts
- Validate IPv4 network boundaries and supported CIDR prefixes
- Generate largest-first VLSM allocations without overlaps
- Persist network addresses, masks, usable ranges, broadcasts, and capacities
- Reject plans that exceed the selected base network without partial updates
- Restrict regular users to their own records
- Provide administrators with read-only project oversight and live statistics
- Access the complete workflow through Django templates rather than Django Admin

### Standard account features

- Account registration with required-field, email, uniqueness, and password-confirmation validation
- Secure password hashing through Django authentication
- Login, POST-only logout, session handling, and clear user feedback
- Protected pages that redirect anonymous users to the login page
- Separate Regular User and Administrator dashboards
- Server-side role authorization that prevents cross-role dashboard access
- Profile viewing and editing, including persistent profile photos, for the currently authenticated user
- PostgreSQL persistence through Supabase
- Automated tests for registration, authentication, authorization, and profile ownership

Explain Mode, scenario comparison, PDF reporting, and CSV/JSON exports are **future work**. The existing address visualization and inspector remain available; they do not constitute the deferred step-by-step Explain Mode.

## Technology stack

| Area | Technology |
| --- | --- |
| Application | Python 3.14 and Django 6.1 |
| Frontend | Django templates, HTML, and CSS |
| Database | PostgreSQL through Supabase |
| Image storage | Supabase Storage |
| Authentication | Django authentication and database-backed sessions |
| Static files | Django staticfiles and WhiteNoise |
| Hosting | Render Free with Gunicorn |
| Testing | Django test framework |

Production uses hosted PostgreSQL exclusively. SQLite is available only for independent offline development data. React, Next.js, and Vue are not used.

## Project structure

```text
accounts/             Account model, forms, authentication, profile, and admin tools
dashboard/            Role-based dashboard views, routes, authorization, and tests
network_projects/     Project CRUD, subnet requirements, allocation service, and tests
static/css/           Application styles
templates/accounts/   Registration, login, profile, and shared account templates
templates/dashboard/  Regular User and Administrator dashboard templates
vlsmatic/             Django project settings and root URL configuration
manage.py             Django management entry point
requirements.txt      Python dependencies
.env.example          Safe environment-variable template
```

Detailed explanations of every current database table, relationship, constraint, and maintenance requirement are available in [DATABASE.md](DATABASE.md).

## Prerequisites

Install the following before running the project locally:

- Git
- Python 3.14
- PostgreSQL client libraries or PostgreSQL 18 command-line tools on Windows
- Access to Supabase for remote development (optional for offline development)

## Local setup

### 1. Clone the repository

```powershell
git clone https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01.git
cd "VLSMatic-Santillan-RalphLawrence-G01"
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Create the local environment file

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Update `.env` with local values:

```env
DEPLOYMENT_ENV=development
APP_ENV=auto
DJANGO_SECRET_KEY=replace-with-a-generated-secret
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://localhost:8000
LOCAL_HTTP=True
SECURE_SSL_REDIRECT=False
SECURE_HSTS_SECONDS=0
PROFILE_PHOTO_STORAGE=supabase
```

Automatic development mode tries an authenticated PostgreSQL connection with a five-second connection timeout at server startup. If remote configuration is missing or unavailable, it selects `local.sqlite3` and local photos in `media/`. Both are ignored by Git. Provide the Supabase values in `.env.example` to prefer remote development.

Use `APP_ENV=local` to select offline data immediately. Use `APP_ENV=remote` to require PostgreSQL without fallback. Local and remote accounts, sessions, and plans are independent; no data is copied or synchronized. Restart the server to retry remote mode. The selected database remains fixed across requests and development reloads.

PowerShell and the browser developer console report the requested and active modes. Browser metadata contains no credentials, database hosts, or connection URLs. Process environment variables take precedence over `.env`.

Generate a Django secret key locally with:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Do not add quotation marks, angle brackets, or the variable name when copying values into an environment-variable field. URL-encode reserved password characters inside `DATABASE_URL`; for example, `#` becomes `%23`.

Never commit `.env`, database credentials, Django secret keys, or private account passwords. Only dedicated public demonstration credentials belong in this README.

### 5. Explicit database maintenance

Tests, migrations, data import/export, and demo seeding require an explicit database mode. Development-server startup automatically applies local migrations when SQLite is selected; an initialization failure stops startup.

```powershell
$env:APP_ENV="local"
python manage.py migrate
```

### 6. Run the application

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in a browser.

To restore automatic mode after explicit maintenance, run `$env:APP_ENV="auto"` before starting the server. For PowerShell diagnostics and safe restart:

```powershell
.\scripts\dev-server.ps1
.\scripts\dev-server.ps1 -Restart -Environment auto
```

The helper stops only a runserver whose command line identifies this project. Stop servers launched with a relative `manage.py` path using Ctrl+C in their original terminal when the helper cannot verify ownership.

## Supabase configuration

Use the Supabase Session Pooler connection on port `5432` for Render and persistent local development, with SSL enabled. The Transaction Pooler on `6543` remains supported; the application disables prepared statements on that port.

A Supabase session-pooler URL generally follows this structure:

```text
postgresql://postgres.PROJECT_REFERENCE:URL_ENCODED_PASSWORD@POOLER_HOST:5432/postgres
```

Copy the connection details from the Supabase project dashboard. Do not copy real values into documentation or source files.

### Profile-photo storage

In the Supabase dashboard, open **Storage**, create a public bucket named `profile-photos`, and keep its file-size limit at or above 5 MB. The profile editor provides an interactive crop-and-zoom dialog; the server then validates the result, corrects its orientation, and stores it as an optimized 512-by-512 WebP image.

Copy the project URL and secret key from Supabase into `.env` locally and Render environment variables for production. Keep the secret server-only: never place it in templates, JavaScript, screenshots, documentation values, or Git. The legacy `SUPABASE_SERVICE_ROLE_KEY` remains accepted when the new secret key is absent.

## Windows PostgreSQL client setup

If Windows Application Control blocks Psycopg's bundled binary, install the official PostgreSQL command-line tools and use the trusted system `libpq` implementation for the current PowerShell session:

```powershell
$env:Path = "C:\Program Files\PostgreSQL\18\bin;$env:Path"
$env:PSYCOPG_IMPL = "python"
python manage.py check
python manage.py migrate
python manage.py runserver
```

## Accounts and roles

### Dedicated public demonstration accounts

Run `python manage.py seed_demo` with explicit `APP_ENV=local` or `APP_ENV=remote`. These accounts exist only in the selected database after seeding succeeds:

| Role | Username | Test password |
| --- | --- | --- |
| Regular User | `demo_student` | `Student-Demo-327!` |
| Administrator | `demo_admin` | `Admin-Demo-327!` |

These are public test passwords, not personal credentials. The demo administrator has the application role without Django staff or superuser access. The command creates a group and a saved `192.168.10.0/24` plan with 100-, 30-, and 10-host requirements. Rerunning preserves existing records; conflicting identities or changed credentials fail and roll back the command rather than overwrite accounts.

VLSMatic currently defines two application roles:

- **Regular User:** assigned automatically during public registration; can access the Regular User dashboard and manage only their own profile.
- **Administrator:** assigned through a trusted management command; can access the Administrator dashboard and staff functionality.

Create a Django superuser:

```powershell
python manage.py createsuperuser
```

Assign an existing account the VLSMatic Administrator role:

```powershell
python manage.py promote_admin USERNAME
```

A Django superuser is a permission level, while Administrator is the custom VLSMatic application role. Assign both when an account needs access to Django administration and the VLSMatic Administrator dashboard.

## Application routes

| Route | Purpose |
| --- | --- |
| `/register/` | Create a Regular User account |
| `/login/` | Authenticate an existing account |
| `/logout/` | End the active session through a POST request |
| `/dashboard/` | Redirect to the dashboard for the authenticated role |
| `/dashboard/user/` | Regular User dashboard and group join-code panel |
| `/groups/join/` | Join an open workspace group via POST with a join code |
| `/console/` | Unified Administrator Console (Overview, Groups, Users) |
| `/console/groups/<slug>/` | Manage a workspace group, join code, members, and member projects |
| `/console/users/<username>/` | Regulate a user account and inspect their projects (read-only) |
| `/profile/` | View and update the authenticated user's profile |
| `/projects/` | List the signed-in user's own network projects |
| `/projects/new/` | Create a network project with live CIDR boundary validation |
| `/projects/<slug>/` | Manage requirements and inspect saved VLSM allocation results |
| `/admin/` | Redirects to the unified Administrator Console (`/console/`) |
| `/health/` | Public, uncached database health: 200 or sanitized 503 |

## Testing

Run the complete Django test suite offline against an isolated local SQLite test database:

```powershell
$env:APP_ENV="local"
$env:DEPLOYMENT_ENV="development"
$env:LOCAL_HTTP="True"
$env:DEBUG="True"
$env:SECURE_SSL_REDIRECT="False"
$env:PROFILE_PHOTO_STORAGE="local"
.\.venv\Scripts\python.exe manage.py test --noinput
```

To run the full suite including PostgreSQL row-locking concurrency tests against an isolated local PostgreSQL instance:

```powershell
$env:APP_ENV="remote"
$env:DATABASE_URL="postgresql://USER:PASSWORD@127.0.0.1:5432/postgres"
$env:DATABASE_SSL_REQUIRE="False"
$env:PROFILE_PHOTO_STORAGE="local"
$env:DEBUG="True"
$env:SECURE_SSL_REDIRECT="False"
$env:PSYCOPG_IMPL="python"
.\.venv\Scripts\python.exe manage.py test --noinput
```

Run Django configuration and migration drift checks:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

Tests must always use an isolated test database and must never target production data.

## Render deployment

The following is the deployment runbook. Live provisioning and incognito verification remain pending until Render is connected and the service is created.

1. Merge tested work into `develop`, then merge a release PR from `develop` into `main`.
2. Create a Render Blueprint from this repository's `main` branch using `render.yaml`. Use the Free web service and retain Supabase as the database.
3. Supply the Supabase session-pooler `DATABASE_URL`, `SUPABASE_URL`, and server-only `SUPABASE_SECRET_KEY`. The Blueprint generates the Django secret.
4. Set `ALLOWED_HOSTS` to the actual assigned hostname and `CSRF_TRUSTED_ORIGINS` to its HTTPS origin. Examples: `your-service.onrender.com` and `https://your-service.onrender.com`. Save and redeploy if the hostname is assigned after initial creation.
5. Keep the production settings listed below. For initial demo data, optionally set `SEED_DEMO=true` for a build, then remove it after successful seeding.
6. Confirm Gunicorn starts and `/health/` succeeds. Test both roles in incognito: accounts, project CRUD, allocation, uploads, ownership restrictions, group controls, static assets, and custom 404. Verify saved data and photos survive redeployment.
7. Replace the pending Deployment Link above with the verified URL and record the actual deployment date. Disable Vercel's Git auto-deployments in Vercel after Render is verified.

Production environment variables:

```text
DEPLOYMENT_ENV=production
APP_ENV=remote
DJANGO_SECRET_KEY
DATABASE_URL
DATABASE_SSL_REQUIRE=True
DEBUG=False
LOCAL_HTTP=False
ALLOWED_HOSTS
CSRF_TRUSTED_ORIGINS
SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=31536000
SUPABASE_URL
SUPABASE_SECRET_KEY
SUPABASE_PROFILE_BUCKET=profile-photos
PROFILE_PHOTO_STORAGE=supabase
```

Build command: `bash scripts/render-build.sh`. It installs dependencies, checks production settings, collects static assets, applies hosted migrations, and optionally seeds demo data. Any failure stops deployment.

Start command:

```sh
gunicorn vlsmatic.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120 --access-logfile - --error-logfile -
```

Gunicorn runs on Render Linux; Windows development uses Django's development server. Production rejects local/automatic mode, debug mode, insecure HTTP settings, non-PostgreSQL databases, wildcard hosts, and missing storage credentials. Render supplies the HTTPS proxy header trusted by Django.

CI runs PostgreSQL and SQLite tests on Python 3.14, checks migration drift, validates production settings, collects static files, and checks Gunicorn configuration. Production validation uses example credentials without connecting to Supabase.

Render Free may sleep and Supabase Free may pause inactive projects. Check availability until grades are released; wake the site before submission and allow for a cold start. See [Render's Django guide](https://render.com/docs/deploy-django), [free-service limits](https://render.com/docs/free), and [Supabase project pausing](https://supabase.com/docs/guides/platform/free-project-pausing).

Before submission, confirm the public repository, the committed Final SRS, working test accounts, and the deployment in incognito. All assessed commits, pushes, the SRS, and the final `develop` into `main` merge must finish by **December 8, 2026, 11:59 PM Asia/Manila**.

## Development workflow

Do not develop features, hardening fixes, or documentation changes directly on `main` or `develop`.

1. Update your local `develop` branch (`git checkout develop; git pull origin develop`).
2. Create a focused work branch from `develop` (for example `hardening/data-integrity`, `test/pd3-regression-coverage`, `fix/login-validation`, or `docs/pd3-report-and-readme`).
3. Implement and test the change. If it modifies a model or migration, update [DATABASE.md](DATABASE.md) in the same branch.
4. Commit with a clear message and push the work branch to GitHub.
5. Open a pull request targeting `develop` and wait for GitHub Actions PostgreSQL checks to pass before merging.
6. Preserve merged work branches for audit history.
7. Once an entire increment is complete and verified on `develop`, open a release pull request from `develop` into `main`.

Keep `main` deployable at all times and never commit secrets, `.env` files, or local database artifacts.

## Project credit

- **Developer:** Ralph Lawrence Santillan
- **Section:** G01
- **Course:** CSIT327 – Information Management 2

## Repository

[VLSMatic-Santillan-RalphLawrence-G01](https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01)
