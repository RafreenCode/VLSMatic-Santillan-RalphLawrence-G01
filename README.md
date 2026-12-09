# VLSMatic

VLSMatic is a full-stack Django IPv4 subnet-planning application built for **CSIT327 -- Information Management 2**. It provides account management, role-based workspaces, saved Variable Length Subnet Mask (VLSM) project planning, an interactive address-space visualizer with a synchronized inspector, and administrator oversight through server-rendered Django templates, HTML, CSS, and vanilla JavaScript.

| Field | Details |
| --- | --- |
| **Live Deployment** | [https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/](https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/) |
| **Health Endpoint** | [https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/health/](https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/health/) |
| **GitHub Repository** | [https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01](https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01) |
| **Hosting Tier** | Render Free Web Service (Gunicorn) + Supabase PostgreSQL and Storage |
| **Author** | Ralph Lawrence Santillan -- Section G01 (CSIT327) |

> **Availability Notice:** The live deployment runs on Render's Free tier and connects to Supabase Free. Render Free services sleep after inactivity (so the first request may take a brief cold start), and inactive Supabase Free projects may pause. Availability is not guaranteed always-on.

---

## Table of Contents

1. [Public Demonstration Accounts](#public-demonstration-accounts)
2. [Application Capabilities](#application-capabilities)
3. [Technology Stack](#technology-stack)
4. [Project Structure](#project-structure)
5. [Local Development Setup](#local-development-setup)
6. [Development Database Modes](#development-database-modes)
7. [Production Deployment (Render and Supabase)](#production-deployment-render-and-supabase)
8. [Application Routes](#application-routes)
9. [Testing and Verification Status](#testing-and-verification-status)
10. [Development Workflow](#development-workflow)

---

## Public Demonstration Accounts

The following intentionally public test accounts are seeded with `python manage.py seed_demo` for instructor review and live evaluation:

| Role | Username | Password | Privileges |
| --- | --- | --- | --- |
| **Regular User** | `demo_student` | `Student-Demo-327!` | Standard workspace access; owns sample VLSM projects |
| **Administrator** | `demo_admin` | `Admin-Demo-327!` | Application Administrator console access (no Django staff or superuser privileges) |

**Seeded Sample Data:** Running `python manage.py seed_demo` (with explicit `APP_ENV=local` or `APP_ENV=remote`) idempotently creates the demonstration accounts, a workspace group, and a saved project named **PD4 Campus Network** (`192.168.10.0/24`) with named host requirements of **100**, **30**, and **10**. Rerunning preserves existing records; conflicting identities or altered credentials fail and roll back rather than overwriting accounts.

---

## Application Capabilities

### Core Feature: VLSM Project Planning

- **Project Management:** Create, view, update, and delete user-owned IPv4 network projects with validated base network addresses and CIDR prefixes (`/0` through `/30`).
- **Subnet Requirements:** Add, edit, and delete named subnet requirements with validated host counts inside each project.
- **Largest-First VLSM Allocation:** Computes non-overlapping subnet blocks ordered by largest host need first and persists each allocation's network address, prefix length, subnet mask, usable host range, broadcast address, and capacity.
- **Atomic Plan Integrity:** Rejects plans that exceed the project boundary and rolls back without leaving partial allocations or corrupting the last valid plan.
- **Planning Studio UI:** Interactive address-space visualization, synchronized subnet inspector, and allocation ledger delivered through Django templates and vanilla JavaScript.

### Standard Account, Workspace, and Oversight Features

- **Authentication:** Public registration (assigning the Regular User role), login, POST-only logout, database-backed sessions, and login protection on all workspace routes.
- **Role-Based Dashboards:** Dedicated Regular User dashboard and unified Administrator Console (`/console/`) enforced by server-side role checks.
- **Profile Management:** Authenticated profile editing with an interactive crop-and-zoom profile photo editor; server-side validation converts uploads to orientation-corrected `512x512` WebP images stored in Supabase Storage in production.
- **Workspace Groups and Oversight:** Administrators can create and manage workspace groups, rotate or toggle join codes, manage memberships, regulate user accounts, and inspect user projects in read-only mode.

### Reliability and Security Hardening (PD3)

- Server-side form and model validation across all core and account workflows.
- Strict ownership enforcement preventing cross-user access or modification via URL manipulation.
- CSRF protection on every POST form and `@require_POST` enforcement on all state-changing endpoints.
- Case-insensitive uniqueness constraints, parent-project-first row locking for concurrent allocations, administrator lockout protection, and branded custom `403`, `404`, and `500` error pages.

### Deferred Future Work

The following features are **not implemented** in the current release and remain deferred future work:

- **Explain Mode** (interactive step-by-step binary and CIDR allocation walkthrough; the existing address-space visualization and synchronized inspector are part of the current Planning Studio and do not constitute Explain Mode)
- **CSV and JSON exports**
- **Printable PDF allocation reporting**
- **Scenario comparison**

---

## Technology Stack

| Layer | Technology / Exact Version (`requirements.txt`) |
| --- | --- |
| **Runtime** | Python `3.14` (`.python-version`: `3.14`; Render target: `3.14.7`) |
| **Web Framework** | `Django==6.1.3` |
| **Frontend** | Server-rendered Django templates, HTML, CSS, and vanilla JavaScript (no React, Next.js, or Vue) |
| **Database Driver & Parsing** | `psycopg[binary]==3.3.2`, `dj-database-url==3.1.0` |
| **Production Database** | PostgreSQL via Supabase (data and Django database-backed sessions) |
| **Image Processing & Storage** | `Pillow==12.0.0`, Supabase Storage (`profile-photos` bucket) |
| **Static Assets** | Django `staticfiles` and `whitenoise==6.11.0` |
| **Production WSGI Server** | `gunicorn==27.0.1` (Linux / Render; `sys_platform != "win32"`) |
| **Environment Loading** | `python-dotenv==1.2.1` |
| **Testing** | Django test runner (`manage.py test`) |

---

## Project Structure

```text
accounts/             Custom User/Role/WorkspaceGroup models, auth, profile, seed_demo, and tests
dashboard/            Regular User dashboard, unified Admin Console, role decorators, and tests
network_projects/     Project/requirement CRUD, VLSM allocation engine, integrity checks, and tests
vlsmatic/             Django settings, root URL routing, WSGI entry point, and /health/ view
templates/            Server-rendered HTML templates (accounts, dashboard, projects, 403/404/500)
static/               CSS (including planning-studio.css), vanilla JS, and brand images
scripts/              render-build.sh (Render Linux build) and dev-server.ps1 (Windows helper)
docs/                 Final SDD/SRS PDF (VLSMatic-Santillan-RalphLawrence-G01-SDD.pdf), Progress Report, and historical PD2/PD3 reports
DATABASE.md           Detailed schema, constraints, relationships, and migration guide
render.yaml           Reference Render service specification
requirements.txt      Pinned Python dependencies
.env.example          Safe environment-variable template (no real secrets)
```

For full table definitions, constraints, `on_delete` rules, and migration notes, see [DATABASE.md](DATABASE.md).

---

## Local Development Setup

Start here to run VLSMatic on your own computer. This walkthrough uses **local SQLite**, needs no PostgreSQL installation or Supabase account, and keeps data on your machine. Internet access is needed to download Git, Python, and dependencies; local use after installation can run offline.

**For coding agents:** Read [AGENTS.md](AGENTS.md) before changing files. Run commands from the directory containing `manage.py`, use the repository's virtual-environment interpreter, and stop at a failed command before proceeding. Use explicit `APP_ENV=local` for local checks, migrations, seeding, and tests. Never substitute a production database URL or print private `.env` contents into logs.

### 1. Install and verify Git and Python

Install [Git for your operating system](https://git-scm.com/install/) and **Python 3.14** from [Python's official downloads](https://www.python.org/downloads/). Select the 3.14 release series rather than assuming the newest Python release matches this project.

On Windows, follow the [official Python installation guide](https://docs.python.org/3.14/using/windows.html). With the Python install manager, `py install 3.14` installs the required runtime. If using the traditional installer, enable its PATH option. Close and reopen PowerShell (and your editor's terminal) after installation, then check:

```powershell
git --version
py -3.14 --version
```

Expect a Git version and `Python 3.14.x`. If `py` is unavailable but `python --version` reports `3.14.x`, use `python` in place of `py -3.14` when creating the virtual environment. If neither works, resolve installation/PATH issues in [Troubleshooting](#troubleshooting) first.

### 2. Clone and enter the project (Windows PowerShell)

```powershell
git clone https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01.git
cd "VLSMatic-Santillan-RalphLawrence-G01"
Test-Path .\manage.py
```

The last command must print `True`. If you already have a checkout, enter its directory instead of cloning over it. Inspect `git status` and preserve existing work; contributors should create a work branch from `develop` as described in [Development Workflow](#development-workflow).

### 3. Create the virtual environment and install dependencies

A virtual environment (`.venv`) holds this project's Python packages separately from other projects. Create it once per checkout:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Expect Python `3.14.x`, successful installation, and `No broken requirements found.` Stop and resolve any installation error before running Django. Do not change pinned versions to work around a failed install.

Activation is optional because the commands here call `.venv`'s Python directly. To activate it for interactive work:

```powershell
.\.venv\Scripts\Activate.ps1
python -c "import sys; print(sys.executable)"
```

The path should end in this project's `.venv\Scripts\python.exe`. If activation is blocked by PowerShell policy, continue using the explicit interpreter commands; no policy change is required. Run `deactivate` to leave an activated environment. A new terminal needs activation again if you want to use bare `python`.

### 4. Prepare local settings

Create the settings file only if it does not already exist:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Keep an existing `.env`; do not overwrite its private settings. It is ignored by Git. Shell environment variables override `.env` values. The following settings deliberately select offline development even if your shell or `.env` previously selected production:

The new `.env` copied from `.env.example` starts with `APP_ENV=local`, so migrations and demo seeding also work in a fresh terminal. If you already have `.env` with `APP_ENV=auto`, keep it and use the explicit terminal setting below before running those commands.

```powershell
$env:DEPLOYMENT_ENV="development"
$env:RENDER="false"
$env:APP_ENV="local"
$env:LOCAL_HTTP="True"
$env:DEBUG="True"
$env:SECURE_SSL_REDIRECT="False"
$env:SECURE_HSTS_SECONDS="0"
$env:ALLOWED_HOSTS="localhost,127.0.0.1"
$env:CSRF_TRUSTED_ORIGINS="http://localhost:8000,http://127.0.0.1:8000"
$env:PROFILE_PHOTO_STORAGE="local"
```

These assignments apply to the current terminal and its child processes, not permanently to Windows. Repeat them in a new terminal. No real database, Supabase credentials, or custom secret key is needed for this offline recipe. Never use the example secret key for production or commit real credentials.

### 5. Initialize local data and demo accounts

In the same terminal, run each command and check that it succeeds:

```powershell
.\.venv\Scripts\python.exe manage.py migrate --noinput
.\.venv\Scripts\python.exe manage.py seed_demo
```

Expect migrations to finish and `Demo data ready. Existing accounts, passwords, groups, and plans were preserved.` Seeding creates the [public demonstration accounts](#public-demonstration-accounts), a group, and the **PD4 Campus Network** project with host requirements of 100, 30, and 10.

Rerunning the seed command preserves existing demo records. Conflicting identities or changed demo credentials cause a rollback and an error; resolve the conflict deliberately rather than deleting the database or overwriting accounts. Local server startup automatically applies local migrations, but **does not seed demo accounts**.

### 6. Start and check the app

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

Expect `Requested: LOCAL | Active: LOCAL | Database: SQLite` and a server URL. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/), sign in as `demo_student` using the [demo credentials](#public-demonstration-accounts), and find **PD4 Campus Network** in the project list. Check `demo_admin` in a separate session or after logging out. Keep the terminal open; press `Ctrl+C` to stop the server. Local data remains in `local.sqlite3`, and uploaded photos remain in `media/`.

For automated verification, continue with [Running Tests Locally](#running-tests-locally). Tests do not need a running server.

### Returning to the project later

Open PowerShell, `cd` into your checkout, repeat the settings block in step 4, then run `.\.venv\Scripts\python.exe manage.py runserver`. You do not need to recreate `.venv`, copy `.env`, or seed again. Reinstall from `requirements.txt` when dependencies change. If `.venv` is missing or uses the wrong Python version, create a fresh environment first.

### macOS and Linux equivalent (bash/zsh)

Install Git and Python 3.14 using the official links above or your operating system's supported package manager. Verify `git --version` and `python3.14 --version`. On Linux, install your distribution's matching Python 3.14 venv package if `venv`/`ensurepip` is unavailable; do not replace the system Python.

```sh
git clone https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01.git
cd VLSMatic-Santillan-RalphLawrence-G01
test -f manage.py
python3.14 -m venv .venv
./.venv/bin/python --version
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m pip check
[ -e .env ] || cp .env.example .env

export DEPLOYMENT_ENV=development RENDER=false APP_ENV=local
export LOCAL_HTTP=True DEBUG=True SECURE_SSL_REDIRECT=False SECURE_HSTS_SECONDS=0
export ALLOWED_HOSTS=localhost,127.0.0.1
export CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
export PROFILE_PHOTO_STORAGE=local

./.venv/bin/python manage.py migrate --noinput
./.venv/bin/python manage.py seed_demo
./.venv/bin/python manage.py runserver
```

Run commands in order and stop if one fails. Activation is optional: `source .venv/bin/activate` enables bare `python`, and `deactivate` leaves it. For later sessions, enter the checkout, repeat the `export` lines, and run the server with `./.venv/bin/python`. See the same login checks in step 6.

### Optional automatic database selection

Use this only after the local walkthrough works. `auto` attempts the configured PostgreSQL database and otherwise falls back to SQLite; it does not mean automatic test execution. Keep the development settings from step 4, then:

```powershell
$env:APP_ENV="auto"
.\.venv\Scripts\python.exe manage.py runserver
```

On macOS/Linux, use `export APP_ENV=auto` followed by `./.venv/bin/python manage.py runserver`. Inspect the printed **Active** mode before logging in. If you want guaranteed offline use without a remote connection attempt, keep `APP_ENV=local`.

The commands above set `auto` only in the current terminal. To use it for future development-server sessions, change `APP_ENV=local` to `APP_ENV=auto` in your own `.env`. Before later migrations, seeding, or tests, set `APP_ENV=local` or `APP_ENV=remote` in that terminal to select the database explicitly.

Only configure an authorized development PostgreSQL database for remote development; do not use production for tests or setup experiments. Remote mode needs a suitable secret key, database URL, and SSL configuration. The offline settings above keep photos local; remote Supabase photo storage requires separate credentials. SQLite and PostgreSQL do not synchronize accounts, passwords, sessions, photos, or projects. Seeding SQLite does not create accounts in PostgreSQL. Return to `APP_ENV=local` before local maintenance or tests; `auto` is rejected for those commands.

The existing Windows helper diagnoses the selected database and port, or restarts a verified project server. It does not install dependencies, seed accounts, or run tests:

```powershell
.\scripts\dev-server.ps1 -Environment local
.\scripts\dev-server.ps1 -Restart -Environment local
```

### Creating administrative accounts locally

With the local settings from step 4 and migrations applied:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py promote_admin USERNAME
```

Replace `USERNAME` with the account you intend to promote. On macOS/Linux, use `./.venv/bin/python` instead. `promote_admin` assigns the VLSMatic Administrator role and sets `is_staff=True` and `is_superuser=True`. The public `demo_admin` intentionally has neither flag; do not promote it because its password is public.

### Troubleshooting

| Symptom | Likely cause and recovery |
| --- | --- |
| `git`, `py`, or `python` is not recognized | Install the missing tool, reopen the terminal, and repeat step 1. On Windows, try `py -3.14 --version`; use `python` only after confirming it reports 3.14.x. |
| `python` opens the Microsoft Store or selects the wrong runtime | Use `py -3.14`. Inspect `Get-Command python,py -ErrorAction SilentlyContinue`; follow the official Windows Python guide to repair PATH or App execution aliases for your installation. |
| `Activate.ps1` cannot run because scripts are disabled | Skip activation and use `.\.venv\Scripts\python.exe` directly. Do not change machine-wide execution policy for setup. |
| `.venv` Python is missing or has the wrong version | Verify the checkout directory and create a dedicated environment with Python 3.14. Preserve an old environment until you confirm it contains no needed files; never delete your database as part of this fix. |
| `No module named django`, missing packages, or bare `pip` is missing | Run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. Confirm `sys.executable` points into this checkout's `.venv`; use `-m pip` instead of bare `pip`. |
| Package download, TLS, proxy, or wheel installation fails | Check connectivity, system time, and approved proxy/certificate settings; upgrade pip in `.venv` and retry. Keep TLS verification enabled and dependency pins unchanged. Check that the interpreter is Python 3.14 for your platform. |
| `No module named venv` or `ensurepip` on Linux | Install the matching venv package for your Python 3.14 distribution, then create the environment again. |
| `manage.py` is missing | Change into the cloned repository root; `Test-Path .\manage.py` must return `True`. |
| `Set APP_ENV=local or APP_ENV=remote explicitly` | Set `APP_ENV=local` in the same terminal before migrations, seeding, or tests. `auto` is for development startup. |
| Production validation error, HTTPS redirect, or login/cookie trouble on localhost | Reapply the full local settings block, including `RENDER=false`, and restart the server. Shell variables override `.env`; changing `.env` alone may not change the current shell. Use the documented HTTP URL. |
| `no such table`, missing migrations, or database initialization failure | Select `APP_ENV=local`, run `migrate --noinput`, and inspect any error before seeding or restarting. Do not use `makemigrations` as a setup repair or delete existing data. |
| Demo login fails or the sample project is missing | Check the server's active database mode, run migrations and `seed_demo` explicitly against local mode, and use the published credentials. A remote account does not automatically exist locally. |
| Seeding reports an existing username/email or changed credentials | The command protects existing accounts and rolls back. Preserve the data and investigate the conflict; use a separate clean checkout for an untouched demonstration dataset. |
| Port 8000 is already in use | Stop your own server with `Ctrl+C`, or use `manage.py runserver 127.0.0.1:8001`. For form submissions on port 8001, update `CSRF_TRUSTED_ORIGINS` to include its HTTP origins. Do not kill an unrelated process. |
| PostgreSQL or Supabase is unavailable | Use the full offline local recipe. `auto` may fall back to separate SQLite data; explicit `remote` does not fall back. |
| Windows blocks Psycopg's bundled binary | If you have a trusted PostgreSQL client installation, use the fallback below; otherwise report the exact import/install failure. PostgreSQL client tools are not a prerequisite for normal SQLite setup. |

#### Optional Windows PostgreSQL client fallback (`libpq`)

Only when the bundled Psycopg implementation is blocked and a trusted PostgreSQL client is installed, use its actual `bin` directory. For example, for PostgreSQL 18:

```powershell
$env:Path = "C:\Program Files\PostgreSQL\18\bin;$env:Path"
$env:PSYCOPG_IMPL = "python"
```

This affects the current terminal. It does not install PostgreSQL, provision a database, or bypass an organization's application-control policy.

---

## Development Database Modes

| `APP_ENV` Value | Behavior |
| --- | --- |
| `auto` | Attempts an authenticated remote PostgreSQL connection at startup (5-second timeout). If unavailable or unconfigured, falls back to independent `local.sqlite3` and local photos in `media/`. |
| `local` | Explicitly selects offline `local.sqlite3` and local `media/` storage immediately. |
| `remote` | Requires remote PostgreSQL with no fallback; startup fails if unreachable. |

Key runtime rules:

- **Fixed per server run:** Database selection stays locked across HTTP requests and development auto-reloads. Restart the server to retry remote PostgreSQL.
- **No synchronization:** Local SQLite and remote PostgreSQL maintain completely separate accounts, sessions, profile photos, and VLSM plans.
- **Automatic local migration:** When development startup selects SQLite, local migrations run automatically before serving requests (startup aborts if initialization fails).
- **Explicit command modes:** `test`, `migrate`, `seed_demo`, and data import/export commands reject `APP_ENV=auto` and require explicit `local` or `remote`.
- **Production enforcement:** `DEPLOYMENT_ENV=production` rejects SQLite and `APP_ENV=auto`.
- **Sanitized telemetry:** Both PowerShell output and the browser developer console display the requested and active runtime modes without exposing credentials, hostnames, or connection URLs.

---

## Production Deployment (Render and Supabase)

The live deployment at [https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/](https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/) was provisioned using a **manual Render Web Service setup** connected to GitHub, backed by Supabase PostgreSQL and Supabase Storage. (`render.yaml` is kept in the repository as reference configuration rather than the completed provisioning procedure.)

> **Production Branch:** The live Render Web Service deploys from the `main` branch and connects to Supabase PostgreSQL and Supabase Storage.

### Manual Render Web Service Configuration

1. **Create a Web Service** in Render connected to `RafreenCode/VLSMatic-Santillan-RalphLawrence-G01` using the **Python** runtime on the **Free** plan.
   - Deployed branch: `main`.
2. **Configure Commands and Health Check:**
   - **Build Command:**
     ```sh
     bash scripts/render-build.sh
     ```
     The build script installs dependencies from `requirements.txt`, runs `python manage.py check --deploy --fail-level WARNING`, collects static files via WhiteNoise (`collectstatic --noinput`), applies migrations (`migrate --noinput`), and runs `python manage.py seed_demo` only when `SEED_DEMO=true`. Any failure halts deployment.
   - **Start Command:**
     ```sh
     gunicorn vlsmatic.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120 --access-logfile - --error-logfile -
     ```
   - **Health Check Path:**
     ```text
     /health/
     ```
     Returns uncached HTTP `200` when the database responds, or a sanitized HTTP `503` otherwise.
3. **Configure Production Environment Variables in Render:**

   **Non-secret runtime settings:**
   ```env
   DEPLOYMENT_ENV=production
   APP_ENV=remote
   DEBUG=False
   LOCAL_HTTP=False
   DATABASE_SSL_REQUIRE=True
   SECURE_SSL_REDIRECT=True
   SECURE_HSTS_SECONDS=31536000
   PROFILE_PHOTO_STORAGE=supabase
   SUPABASE_PROFILE_BUCKET=profile-photos
   ALLOWED_HOSTS=vlsmatic-santillan-ralphlawrence-g01.onrender.com
   CSRF_TRUSTED_ORIGINS=https://vlsmatic-santillan-ralphlawrence-g01.onrender.com
   ```

   **Private credentials (supply only in Render's private environment settings -- never commit to Git or documentation):**
   - `DJANGO_SECRET_KEY` -- unique random production secret key
   - `DATABASE_URL` -- Supabase Session Pooler connection URL (port `5432`, SSL enabled)
   - `SUPABASE_URL` -- Supabase project URL
   - `SUPABASE_SECRET_KEY` -- server-only Supabase storage secret key (legacy `SUPABASE_SERVICE_ROLE_KEY` is accepted if `SUPABASE_SECRET_KEY` is unset)

   **Optional one-time seeding variable:** Set `SEED_DEMO=true` for an initial build to populate the public demo accounts and sample project, then remove or disable it after verification.

4. **Production Guardrails:** When `DEPLOYMENT_ENV=production`, Django strictly rejects `APP_ENV=local`, `APP_ENV=auto`, `DEBUG=True`, `LOCAL_HTTP=True`, non-PostgreSQL databases, wildcard hosts, and missing Supabase storage credentials. Render terminates TLS and forwards `X-Forwarded-Proto: https`.

### Supabase Setup

- **Database:** Use the Supabase **Session Pooler** on port `5432` with SSL required (`sslmode=require`). The Transaction Pooler on port `6543` is also supported (prepared statements are automatically disabled on port `6543`). URL-encode reserved password characters inside `DATABASE_URL` (for example, `#` becomes `%23`).
- **Profile-Photo Storage:** Create a public Storage bucket named `profile-photos` with a file-size limit of at least `5 MB`. All uploads are validated and written server-side; never expose `SUPABASE_SECRET_KEY` in templates, JavaScript, or Git.

---

## Application Routes

| Route | Access | Purpose |
| --- | --- | --- |
| `/register/` | Public | Create a Regular User account |
| `/login/` | Public | Authenticate an existing account |
| `/logout/` | Authenticated (POST) | End the active session |
| `/dashboard/` | Authenticated | Redirect to the role-appropriate dashboard |
| `/dashboard/user/` | Regular User | Regular User dashboard and group join-code panel |
| `/groups/join/` | Regular User (POST) | Join an open workspace group with a join code |
| `/console/` | Administrator | Unified Administrator Console (Overview, Groups, Users) |
| `/console/groups/<slug>/` | Administrator | Manage workspace groups, join codes, members, and member projects |
| `/console/users/<username>/` | Administrator | Manage user accounts and inspect projects (read-only) |
| `/profile/` | Authenticated | View and edit profile details and profile photo |
| `/projects/` | Authenticated | List the signed-in user's network projects |
| `/projects/new/` | Authenticated | Create a project with live CIDR boundary validation |
| `/projects/<slug>/` | Project Owner / Admin (RO) | Manage subnet requirements and inspect saved VLSM allocations |
| `/admin/` | Administrator | Redirects to the unified Administrator Console (`/console/`) |
| `/health/` | Public | Uncached database health check (`200` OK or sanitized `503`) |

---

## Testing and Verification Status

Automated coverage includes:

- `network_projects/tests/` -- VLSM allocation, forms, views, integrity, concurrency, migrations, and security
- `accounts/tests/` -- registration, authentication, email integrity, profile, profile photos, admin, and error pages
- `dashboard/tests/` -- authorization, admin console, workspace groups, context, and PD3 regressions
- `vlsmatic/tests.py` -- runtime selection, production settings, and health checks

### Running Tests Locally

Complete dependency installation first. Run these commands from the repository root; no server, demo seeding, Supabase access, or manual test-database creation is needed. Django creates and destroys an isolated SQLite test database, separate from your saved `local.sqlite3` data. Never point tests at production data.

**Windows PowerShell: local checks and SQLite tests**

This block repeats its settings so it also works in a new terminal or after `auto` startup:

```powershell
$env:APP_ENV="local"
$env:DEPLOYMENT_ENV="development"
$env:RENDER="false"
$env:LOCAL_HTTP="True"
$env:DEBUG="True"
$env:SECURE_SSL_REDIRECT="False"
$env:SECURE_HSTS_SECONDS="0"
$env:ALLOWED_HOSTS="localhost,127.0.0.1"
$env:CSRF_TRUSTED_ORIGINS="http://localhost:8000,http://127.0.0.1:8000"
$env:PROFILE_PHOTO_STORAGE="local"
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test --noinput
```

Run each command separately and stop on failure. Agents should check its exit code (`$LASTEXITCODE` in PowerShell) rather than assuming a whole pasted block succeeded. Expected results are no system-check issues, `No changes detected`, and a test summary ending in `OK`. SQLite skips the row-locking concurrency test because it lacks PostgreSQL's `SELECT FOR UPDATE` support; an expected skip is not a failure. Test counts can change as coverage grows.

On a fresh checkout, WhiteNoise may warn that `staticfiles/` does not exist; local development serves source static files without requiring `collectstatic`. Tests may also log intentionally rejected login attempts. Read the final test summary and exit code to determine success.

**macOS/Linux: local checks and SQLite tests**

```sh
export APP_ENV=local DEPLOYMENT_ENV=development RENDER=false
export LOCAL_HTTP=True DEBUG=True SECURE_SSL_REDIRECT=False SECURE_HSTS_SECONDS=0
export ALLOWED_HOSTS=localhost,127.0.0.1
export CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
export PROFILE_PHOTO_STORAGE=local
./.venv/bin/python manage.py check
./.venv/bin/python manage.py makemigrations --check --dry-run
./.venv/bin/python manage.py test --noinput
```

**Optional isolated local PostgreSQL tests**

Use a disposable local PostgreSQL instance with a dedicated test role permitted to create test databases. After applying the local verification settings above, change only the database selection and connection settings below. Replace the placeholders with that local instance's credentials, never production credentials:

```powershell
$env:APP_ENV="remote"
$env:DATABASE_URL="postgresql://USER:PASSWORD@127.0.0.1:5432/vlsmatic_test"
$env:DATABASE_SSL_REQUIRE="False"
$env:DJANGO_SECRET_KEY="ci-only-local-postgres-test-key-not-for-production-123456789"
.\.venv\Scripts\python.exe manage.py test --noinput
```

Create the local base database `vlsmatic_test` beforehand. On macOS/Linux, use equivalent `export` assignments and `./.venv/bin/python`. Use the optional Windows `libpq` fallback only if needed. Restore `APP_ENV=local` before returning to offline work.

### Continuous Integration

[Backend integrity runs on GitHub Actions](https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01/actions/workflows/backend-integrity.yml) provide commit-specific verification. The workflow runs on pushes and pull requests targeting `develop` or `main`: it checks migrations, runs tests against an isolated PostgreSQL 16 service and SQLite, and validates production settings, static asset collection, and Gunicorn configuration with dummy credentials. It does not deploy the app or test production data. Confirm the run for the relevant commit is green; a prior passing run does not verify later changes.

---

## Development Workflow

Do not commit directly to `main` or develop directly on `develop`.

1. Sync local `develop`: `git checkout develop; git pull origin develop`.
2. Create a focused work branch from `develop` (for example `docs/<topic>`, `fix/<issue>`, `hardening/<area>`, or `test/<area>`).
3. Implement and test the change; update [DATABASE.md](DATABASE.md) in the same branch if models or migrations change.
4. Commit with clear messages, push the branch, and open a pull request targeting `develop`.
5. Wait for GitHub Actions checks to pass before merging into `develop`. Preserve merged work branches for audit history.
6. Only when an entire increment is finalized and explicitly approved for release, merge `develop` into `main` through a release pull request.

---

## Project Credit

- **Developer:** Ralph Lawrence Santillan
- **Section:** G01
- **Course:** CSIT327 -- Information Management 2
- **Repository:** [VLSMatic-Santillan-RalphLawrence-G01](https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01)
