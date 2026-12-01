# VLSMatic

VLSMatic is a full-stack Django IPv4 subnet-planning application built for **CSIT327 -- Information Management 2**. It provides account management, role-based workspaces, saved Variable Length Subnet Mask (VLSM) project planning, an interactive address-space visualizer with a synchronized inspector, and administrator oversight through server-rendered Django templates, HTML, CSS, and vanilla JavaScript.

| Field | Details |
| --- | --- |
| **Live Deployment** | [https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/](https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/) |
| **Health Endpoint** | [https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/health/](https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/health/) |
| **GitHub Repository** | [https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01](https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01) |
| **Current Deployed Branch** | `develop` (final release merge and deployment from `main` remain pending) |
| **Hosting Tier** | Render Free Web Service (Gunicorn) + Supabase PostgreSQL and Storage |
| **Author** | Ralph Lawrence Santillan -- Section G01 (CSIT327) |

> **Availability Notice:** The live deployment runs on Render's Free tier and connects to Supabase Free. Render Free services sleep after inactivity (so the first request may take a brief cold start), and inactive Supabase Free projects may pause. Availability is not guaranteed always-on.

---

## Table of Contents

1. [Public Demonstration Accounts](#public-demonstration-accounts)
2. [Application Capabilities](#application-capabilities)
3. [Technology Stack](#technology-stack)
4. [Project Structure](#project-structure)
5. [Production Deployment (Render and Supabase)](#production-deployment-render-and-supabase)
6. [Local Development Setup](#local-development-setup)
7. [Development Database Modes](#development-database-modes)
8. [Application Routes](#application-routes)
9. [Testing and Verification Status](#testing-and-verification-status)
10. [Known Issues](#known-issues)
11. [Remaining Submission Work](#remaining-submission-work)
12. [Development Workflow](#development-workflow)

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
docs/                 Historical PD2 and PD3 reports (Final SRS will be added here when ready)
DATABASE.md           Detailed schema, constraints, relationships, and migration guide
render.yaml           Reference Render service specification
requirements.txt      Pinned Python dependencies
.env.example          Safe environment-variable template (no real secrets)
```

For full table definitions, constraints, `on_delete` rules, and migration notes, see [DATABASE.md](DATABASE.md).

---

## Production Deployment (Render and Supabase)

The live deployment at [https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/](https://vlsmatic-santillan-ralphlawrence-g01.onrender.com/) was provisioned using a **manual Render Web Service setup** connected to GitHub, backed by Supabase PostgreSQL and Supabase Storage. (`render.yaml` is kept in the repository as reference configuration rather than the completed provisioning procedure.)

> **Current Branch Note:** Render deployment logs show the live service currently deploys from `develop`. Merging the finalized increment into `main` and switching Render to deploy from `main` remains pending for final release.

### Manual Render Web Service Configuration

1. **Create a Web Service** in Render connected to `RafreenCode/VLSMatic-Santillan-RalphLawrence-G01` using the **Python** runtime on the **Free** plan.
   - Currently deployed branch: `develop` (to be switched to `main` after the authorized final release merge).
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

## Local Development Setup

### Prerequisites

- Git
- Python `3.14`
- PostgreSQL 18 command-line tools on Windows (recommended when using remote PostgreSQL or running local PostgreSQL concurrency tests)
- Supabase credentials (optional -- not required for offline SQLite development)

### Step-by-Step Setup (Windows PowerShell)

1. **Clone the repository:**
   ```powershell
   git clone https://github.com/RafreenCode/VLSMatic-Santillan-RalphLawrence-G01.git
   cd "VLSMatic-Santillan-RalphLawrence-G01"
   ```

2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Create `.env` from `.env.example`:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Generate a local secret key if needed:
   ```powershell
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
   Never commit `.env`, database credentials, secret keys, or personal passwords.

5. **Run explicit database maintenance (optional for local mode):**
   Local SQLite migrations run automatically before development-server startup when SQLite is selected. Management commands such as `migrate`, `test`, `seed_demo`, and data import/export require an explicit mode (`local` or `remote`):
   ```powershell
   $env:APP_ENV="local"
   python manage.py migrate
   python manage.py seed_demo
   ```

6. **Start the local development server:**
   ```powershell
   $env:APP_ENV="auto"
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/`. You can also inspect database connectivity and restart cleanly using the PowerShell helper:
   ```powershell
   .\scripts\dev-server.ps1
   .\scripts\dev-server.ps1 -Restart -Environment auto
   ```

### Windows PostgreSQL Client Fallback (`libpq`)

If Windows Application Control blocks Psycopg's bundled binary, prepend PostgreSQL 18's `bin` directory and use the Python `libpq` implementation in your current PowerShell session:

```powershell
$env:Path = "C:\Program Files\PostgreSQL\18\bin;$env:Path"
$env:PSYCOPG_IMPL = "python"
```

### Creating Administrative Accounts Locally

```powershell
python manage.py createsuperuser
python manage.py promote_admin USERNAME
```

`promote_admin` assigns the VLSMatic **Administrator** role (`is_staff=True`, `is_superuser=True`) so promoted real accounts have full administrative and superuser privileges. Superuser administrators creating or promoting accounts in `/console/` also grant superuser status, whereas the public `demo_admin` account intentionally omits `is_staff` and `is_superuser` because its password is published above.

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

Automated test suites are organized across three directories:

- `network_projects/tests/` -- VLSM allocation, forms, views, integrity, concurrency, migrations, and security
- `accounts/tests/` -- registration, authentication, email integrity, profile, profile photos, admin, and error pages
- `dashboard/tests/` -- authorization, admin console, workspace groups, context, and PD3 regressions

### Running Tests Locally

Always target an isolated test database; never point tests at production data.

**Offline SQLite test suite:**

```powershell
$env:APP_ENV="local"
$env:DEPLOYMENT_ENV="development"
$env:LOCAL_HTTP="True"
$env:DEBUG="True"
$env:SECURE_SSL_REDIRECT="False"
$env:PROFILE_PHOTO_STORAGE="local"
.\.venv\Scripts\python.exe manage.py test --noinput
```

**Isolated local PostgreSQL suite (includes row-locking concurrency tests):**

```powershell
$env:APP_ENV="remote"
$env:DEPLOYMENT_ENV="development"
$env:DATABASE_URL="postgresql://USER:PASSWORD@127.0.0.1:5432/postgres"
$env:DATABASE_SSL_REQUIRE="False"
$env:PROFILE_PHOTO_STORAGE="local"
$env:DEBUG="True"
$env:SECURE_SSL_REDIRECT="False"
$env:PSYCOPG_IMPL="python"
.\.venv\Scripts\python.exe manage.py test --noinput
```

**System and migration drift checks:**

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

### Verified Results

- **GitHub Actions CI (`Python 3.14`):** Passed **150 tests** on PostgreSQL and **150 tests** on SQLite (with 1 expected PostgreSQL-specific concurrency skip on SQLite), along with migration drift checks, Linux production checks (`check --deploy --fail-level WARNING`), `collectstatic`, and `gunicorn --check-config`.
- **Live Render Browser Verification:** **48 of 49** checks passed against the deployed Render service, confirming registration, both demo logins, VLSM allocation CRUD and rollback, ownership restrictions, CSRF protection, profile-photo upload and removal, POST-only logout, and custom 404 handling. Temporary test projects and photos were cleaned up after testing, and one temporary test account was deactivated.
- **Production Schema Audit:** A read-only Supabase audit confirmed **29 applied migrations** and **0 pending migrations**.
- **Unverified Scope:** Long-term uptime and data/photo persistence across an actual Render redeployment have not yet been verified.

---

## Known Issues

- **Planning Studio Horizontal Overflow on Mobile (`390px` viewport):** At narrow mobile widths (`390px`), an absolutely positioned screen-reader `"Actions"` label escapes the allocation ledger's scroll container (`static/css/planning-studio.css`, around line `3544`), creating horizontal page overflow. Some mobile inspector IP addresses also wrap awkwardly.
  - A browser-only experiment verified that adding `position: relative;` to `.allocation-scroll` removes the page overflow. This fix has **not** yet been applied to source or deployed.

---

## Remaining Submission Work

All assessed commits, pushes, SRS additions, and the final release merge must be completed by **December 8, 2026, 11:59 PM Asia/Manila**.

| Item | Status | Notes |
| --- | --- | --- |
| **Final SRS PDF** | Pending | Waiting on the official SRS template. Must be committed as `docs/VLSMatic-Santillan-RalphLawrence-G01-SRS.pdf`, match the deployed system, list unimplemented items as future work, and include both the live Render URL and GitHub repository URL on the cover page. Existing PDFs in `docs/` are historical PD2 and PD3 reports, not the Final SRS. |
| **Final Release from `main`** | Pending | Requires an authorized release PR from `develop` into `main` and switching the Render Web Service to deploy from `main`, followed by verifying persistence across a redeployment. |
| **Mobile Overflow Fix** | Pending | Optional pre-release CSS fix for `.allocation-scroll` in `static/css/planning-studio.css` on a dedicated branch. |
| **Final Form Submission** | Pending | Submit both the verified live Render deployment URL and GitHub repository URL through the assignment Google Form after incognito verification. |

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
