# ReBoot ⏻

**ReBoot** is an online store for used & new laptops and accessories.
Launching in Lebanon (USD), built to expand to other countries and currencies.

- **Backend** (repository root): Django 5.2 LTS · PostgreSQL · Redis · Celery
- **Front-end** (`front-end/`): Next.js · TypeScript · Tailwind · English/Arabic. See
  [front-end/README.md](front-end/README.md)

Everything runs in Docker.

---

## Contents

1. [Tech stack](#tech-stack)
2. [Quick start: GitHub Codespaces (recommended)](#quick-start-github-codespaces-recommended)
3. [Installation on Windows (WSL + Debian)](#installation-on-windows-wsl--debian)
4. [Verify everything works](#verify-everything-works)
5. [Daily commands](#daily-commands)
6. [Authentication](#authentication)
7. [Set up Google sign-in](#set-up-google-sign-in)
8. [Optional: Python on your machine (IntelliSense, running without Docker)](#optional-python-on-your-machine)
9. [Project structure](#project-structure)
10. [Settings & environment variables](#settings--environment-variables)
11. [Conventions](#conventions)
12. [Troubleshooting](#troubleshooting)
13. [Roadmap](#roadmap)

---

## Tech stack

| Area | Library |
|---|---|
| Framework | Django 5.2 LTS (supported until April 2028) |
| Database | PostgreSQL 17 (psycopg 3) |
| Cache & sessions | Redis (Django's built-in Redis cache) |
| Background jobs | Celery + Redis broker; django-celery-beat (schedules editable in the admin) |
| API | Django Ninja, with OpenAPI docs at `/api/v1/docs` |
| Back office | Django Admin with the Unfold theme |
| Money | django-money (amount + currency; USD / LBP / EUR configured) |
| Translations | django-modeltranslation (English / Arabic) |
| Media files | django-storages → Cloudflare R2 / S3 in production |
| Serving | Gunicorn + WhiteNoise |
| Monitoring | Sentry |
| Authentication | Email / username / phone + password, Google sign-in, JWT access + refresh tokens |
| Front-end | Next.js 16, React 19, TypeScript, Tailwind 4, next-intl (EN/AR), React Hook Form + Zod |
| Tooling | uv, pytest + pytest-django, factory-boy, ruff, django-debug-toolbar, pre-commit, ESLint, Prettier |

---

## Quick start: GitHub Codespaces (recommended)

Run the whole project in the cloud, with VS Code in your browser (or your desktop VS Code).
Nothing to install on your computer. The setup lives in `.devcontainer/`.

### Start it

1. On GitHub, open the repo → green **Code** button → **Codespaces** tab →
   **Create codespace on main**.
2. Wait for the first build (about 5 minutes the first time). The container:
   - installs Python 3.13, Node LTS, Docker, uv and the VS Code extensions
   - creates `.env` with a random secret key and the codespace's public URLs
   - installs the Python packages into `.venv` (for autocomplete) and builds the images
   - starts the stack: Django, Celery worker, Celery beat, PostgreSQL, Redis and the
     Next.js front-end
3. Create your admin login in the VS Code terminal:

   ```bash
   make superuser
   ```

4. Open the **Ports** tab (next to Terminal) and click the globe icon:
   - port **3000**: the website (login, register, account). On the first start, wait about
     a minute while it installs the front-end packages (`make fe-logs` shows progress)
   - port **8000**: `/admin/` back office, `/api/v1/docs` API documentation,
     `/api/v1/health` health check

Everything in [Daily commands](#daily-commands) works the same in the codespace terminal
(`make logs`, `make test`, `make migrations`, …).

### Share a link for testing

Forwarded ports are **private** by default: only you, signed in to GitHub, can open them.
To let someone else test, open the **Ports** tab, right-click the port →
**Port Visibility → Public**. Switch it back to Private afterwards.

The address stays the same for the life of the codespace:
`https://<codespace-name>-8000.app.github.dev`. You can register it as a redirect URL
(e.g. for Google sign-in).

### Free usage and keeping it free

- Personal GitHub accounts include **120 core-hours and 15 GB storage per month**, which is
  about 60 hours on the default 2-core machine.
- Usage counts only while the codespace runs. It **stops automatically after 30 minutes idle**
  (adjust in GitHub → Settings → Codespaces → Default idle timeout).
- Stop it yourself when done: **Ctrl+Shift+P → "Codespaces: Stop Current Codespace"**, or
  from github.com/codespaces.
- Your work (including the database) is kept while the codespace is stopped. Delete old
  codespaces you no longer need to save storage.
- Keep the Codespaces spending limit at **$0** (GitHub → Settings → Billing → Budgets) so you
  are never charged; it simply pauses when the free quota is used up.

### Open it in desktop VS Code instead of the browser

Install the **GitHub Codespaces** extension in VS Code, then **Ctrl+Shift+P →
"Codespaces: Connect to Codespace"**. The code still runs in the cloud, not on your computer.

---

## Installation on Windows (WSL + Debian)

Use this if you prefer running everything locally instead of in Codespaces.

These steps assume a **dedicated Debian WSL distro** for this project, separate from any
work distro, so Git identities, SSH keys and Docker stay separate.

### 0. Requirements

- Windows 10 (21H2+) or Windows 11 with **WSL 2**
- **Debian** installed from the Microsoft Store (or `wsl --install -d Debian` in PowerShell)
- **VS Code** on Windows with the **WSL** extension (`ms-vscode-remote.remote-wsl`)
- About 8 GB RAM and 5 GB free disk space

Check the distro runs on WSL 2 (PowerShell):

```powershell
wsl -l -v          # Debian should show VERSION 2
# if it shows 1:
wsl --set-version Debian 2
```

### 1. Update Debian and install base tools

Open the **Debian** terminal:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git make curl ca-certificates gnupg
```

### 2. Enable systemd (needed so Docker starts automatically)

```bash
sudo tee /etc/wsl.conf > /dev/null <<'EOF'
[boot]
systemd=true
EOF
```

Then in **PowerShell** restart WSL and reopen the Debian terminal:

```powershell
wsl --shutdown
```

Check it worked: `systemctl is-system-running` should print `running` or `degraded`, not an error.

### 3. Install Docker Engine inside Debian

We install Docker directly in Debian. This needs no Docker Desktop licence and keeps Docker
separate from other distros.

```bash
# Docker's official apt repository
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/debian $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Run docker without sudo
sudo usermod -aG docker "$USER"
newgrp docker

# Start on boot and verify
sudo systemctl enable --now docker
docker run --rm hello-world
docker compose version
```

> **Using Docker Desktop instead?** Turn on *Settings → Resources → WSL Integration → Debian*
> and skip this step. Docker Desktop needs a paid subscription at larger companies.

### 4. Set up your personal Git identity and SSH key

Inside Debian only. Your work distro is not affected.

```bash
git config --global user.name  "Your Name"
git config --global user.email "you@personal-email.com"
git config --global init.defaultBranch main

ssh-keygen -t ed25519 -C "you@personal-email.com"    # press Enter for the defaults
cat ~/.ssh/id_ed25519.pub
```

Add the printed key in **GitHub → Settings → SSH and GPG keys → New SSH key**, then test:

```bash
ssh -T git@github.com     # "Hi <your personal username>! You've successfully authenticated..."
```

### 5. Clone the repository

Clone into the **Linux file system** (`~/...`), not `/mnt/c/...`. File access and Docker
are much faster there.

```bash
mkdir -p ~/projects && cd ~/projects
git clone git@github.com:ziadzouhbi1996/ReBoot.git
cd ReBoot
git config user.email     # must show your personal email
```

### 6. Open it in VS Code

```bash
code .
```

The bottom-left corner of VS Code should show **`WSL: Debian`**. Recommended extensions
(install them in WSL when VS Code asks):

- Python (`ms-python.python`)
- Ruff (`charliermarsh.ruff`)
- Docker (`ms-azuretools.vscode-docker`)
- Django (`batisteo.vscode-django`)

### 7. Create your `.env`

```bash
cp .env.example .env
```

Generate a secret key and paste it into `DJANGO_SECRET_KEY` in `.env`:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

The other defaults in `.env.example` work as they are for local development.

### 8. Build and start the stack

```bash
make setup     # builds the Docker images (first time takes a few minutes)
make up        # starts web, worker, beat, db, redis in the background
docker compose ps
```

All five services should be `running`, with `db` and `redis` also `healthy`. The `web`
container applies database migrations automatically on start.

Watch the logs (Ctrl+C to stop watching; the services keep running):

```bash
make logs
```

### 9. Create your admin account

```bash
make superuser     # asks for email + password
```

### 10. Pin dependency versions (once)

```bash
docker compose run --rm web uv lock
git add uv.lock && git commit -m "Pin dependency versions"
```

From then on every build installs exactly the same versions.

---

## Verify everything works

| Check | How | Expected |
|---|---|---|
| Website | http://localhost:3000 | ReBoot home page; Log in / Create account work |
| Admin | http://localhost:8000/admin/ | ReBoot admin login, then dashboard |
| API docs | http://localhost:8000/api/v1/docs | Interactive Swagger page |
| Health | `curl localhost:8000/api/v1/health` | `{"status": "ok", "database": true, "cache": true}` |
| Celery | `make celery-ping` | `pong` |
| Tests | `make test` | all tests pass |
| Migrations in sync | `docker compose run --rm web python manage.py makemigrations --check --dry-run` | `No changes detected` |

> WSL 2 forwards `localhost` to Windows, so these URLs open in your Windows browser.

---

## Daily commands

| Command | What it does |
|---|---|
| `make up` / `make down` | Start / stop all services |
| `make logs` | Follow web, worker and beat logs |
| `make shell` | Django shell |
| `make dbshell` | `psql` into the database |
| `make migrations` | Create migrations after changing models |
| `make migrate` | Apply migrations |
| `make superuser` | Create an admin user |
| `make test` | Run the test suite |
| `make lint` / `make format` | Check / auto-fix code style with ruff |
| `make celery-ping` | Check the Celery worker answers |
| `make fe-logs` | Follow the Next.js front-end logs |
| `make fe-install` | Re-install front-end packages after changing `package.json` |
| `make fe-lint` / `make fe-typecheck` | ESLint / TypeScript checks for the front-end |
| `docker compose build` | Rebuild after changing `pyproject.toml` |

---

## Authentication

Customers can:

- **Register** with first, middle (optional) and last name, username, email, phone and password
- **Log in** with their **email, username or phone number** and password
- **Sign in or sign up with Google**. New Google accounts are sent to **Complete your
  profile** to add a username, phone number and any missing names
- **Log out**, which signs them out on all devices

Phone numbers are stored in international format (`+96170123456`). Lebanese numbers can be
typed without `+961`. Change `PHONE_DEFAULT_REGION` to use another country.

### API endpoints (`/api/v1/auth/`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/register` | none | Create account → `{access, refresh, user}` |
| POST | `/login` | none | `{identifier, password}`: identifier = email, username or phone |
| POST | `/google` | none | `{credential}` (Google ID token): signs in or creates the account |
| POST | `/refresh` | none | `{refresh}` → new `{access}` |
| POST | `/logout` | none | `{refresh}`: invalidates all of the user's tokens |
| GET | `/me` | Bearer | Current user, incl. `profile_complete` and `missing_fields` |
| PATCH | `/me/profile` | Bearer | Complete / update profile |

Validation errors come back as HTTP 400:
`{"detail": "...", "errors": {"field_name": ["message"]}}`.
Login and registration are rate-limited per IP (`AUTH_THROTTLE_RATE`, default `20/m`).

### Authorization

- **Customers**: any active account; API endpoints use `auth=JWTAuth()`
  (`accounts/tokens.py`).
- **Staff**: `is_staff` users. Back-office API endpoints use `auth=StaffAuth()`. Staff log in
  to `/admin/` with the same email, username or phone.
- **Fine-grained roles** (e.g. *Inventory*, *Sales*): create **Groups** in the admin and give
  them permissions. Check them in code with `user.has_perm("app.permission")`.

The Next.js front-end keeps the tokens in httpOnly cookies, so browser JavaScript can't read
them. See [front-end/README.md](front-end/README.md#how-authentication-works).

---

## Set up Google sign-in

Optional. Without it the Google button shows "Google sign-in isn't set up yet" and
everything else works.

1. Go to **console.cloud.google.com** → create a project (e.g. *ReBoot*).
2. **APIs & Services → OAuth consent screen**: choose *External*, set the app name *ReBoot*,
   your support email, and add yourself as a *test user* while the app is in testing.
3. **APIs & Services → Credentials → Create credentials → OAuth client ID**:
   - Application type: **Web application**
   - **Authorized JavaScript origins**: add every address the website is opened from:
     - `http://localhost:3000`
     - your codespace's website address, e.g.
       `https://<codespace-name>-3000.app.github.dev` (shown when the codespace starts)
   - No redirect URIs are needed: the button uses a popup.
4. Copy the **Client ID** (`….apps.googleusercontent.com`) into `.env`:

   ```bash
   GOOGLE_CLIENT_ID=1234567890-abc.apps.googleusercontent.com
   ```

5. Restart so Django and Next.js pick it up: `docker compose up -d --force-recreate web frontend`.

The client ID is public (it's shown in the browser); there is no client secret to keep.

---

## Optional: Python on your machine

Docker runs the app, but VS Code needs a local Python environment for autocomplete,
go-to-definition and running ruff/pytest from the editor. **uv** sets this up in seconds and
installs its own Python 3.13, whatever version Debian ships.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
uv python install 3.13
uv sync                      # creates .venv with all dependencies
```

In VS Code: **Ctrl+Shift+P → "Python: Select Interpreter" → `./.venv/bin/python`**.

**Running Django directly (without the web container):** keep only Postgres and Redis in
Docker and point `.env` at `localhost`:

```bash
docker compose up -d db redis
# in .env:
#   DATABASE_URL=postgres://reboot:reboot@localhost:5432/reboot
#   REDIS_URL=redis://localhost:6379/0
#   CELERY_BROKER_URL=redis://localhost:6379/1
#   CELERY_RESULT_BACKEND=redis://localhost:6379/2
uv run python manage.py migrate
uv run python manage.py runserver
uv run celery -A reboot worker -l info     # second terminal
```

Enable the git hooks so ruff runs on every commit:

```bash
uv run pre-commit install
```

---

## Project structure

Standard Django layout, as created by `django-admin startproject reboot` and
`python manage.py startapp`:

```
manage.py
reboot/                project package
  settings.py          all settings (read from environment / .env)
  urls.py              /admin/, /api/v1/
  api.py               NinjaAPI instance; app routers are mounted here
  celery.py            Celery app (standard Django + Celery setup)
  asgi.py / wsgi.py
core/                  app: abstract base models, /health endpoint, ping task
  models.py  api.py  tasks.py  admin.py  views.py  tests.py  migrations/
accounts/              app: users, login/registration API, Google sign-in, tokens
  models.py  api.py  schemas.py  services.py  tokens.py  backends.py
  managers.py  forms.py  admin.py  tests.py  migrations/
front-end/             Next.js storefront (see front-end/README.md)
templates/  static/  locale/
docker/entrypoint.sh
Dockerfile
docker-compose.yml     web · worker · beat · db · redis
Makefile
pyproject.toml         dependencies (managed with uv)
```

**Adding a new app** (at the project root, the default Django way):

```bash
docker compose run --rm web python manage.py startapp catalog
```

Then add `"catalog"` to `INSTALLED_APPS` in `reboot/settings.py`.

---

## Settings & environment variables

There is one settings module, `reboot.settings`, for every environment. It adapts to the environment:

| Situation | Behaviour |
|---|---|
| `DJANGO_DEBUG=True` (local) | Debug toolbar, console email, local media folder |
| `DJANGO_DEBUG=False` (production) | HTTPS/security headers, WhiteNoise compressed static files, Sentry if `SENTRY_DSN` is set |
| `AWS_STORAGE_BUCKET_NAME` set | Media files stored on Cloudflare R2 / S3 |
| Running `pytest` or `manage.py test` | Fast password hashing, in-memory cache, Celery tasks run immediately |

Main variables (see `.env.example`):

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required. Long random string |
| `DJANGO_DEBUG` | `True` locally, `False` in production |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Full origins, e.g. `https://reboot.example` |
| `DATABASE_URL` | `postgres://user:pass@host:5432/db` |
| `REDIS_URL` | Cache (Redis db 0) |
| `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` | Redis db 1 / db 2 |
| `CORS_ALLOWED_ORIGINS` | The Next.js storefront origin(s) |
| `DEFAULT_CURRENCY` | `USD` |
| `GOOGLE_CLIENT_ID` | Google sign-in (see [Set up Google sign-in](#set-up-google-sign-in)) |
| `PHONE_DEFAULT_REGION` | Country for phone numbers typed without a code (`LB`) |
| `JWT_ACCESS_MINUTES` / `JWT_REFRESH_DAYS` | Token lifetimes (30 minutes / 14 days) |
| `AUTH_THROTTLE_RATE` | Login / register attempts per IP (`20/m`) |
| `AWS_*` | Production media on Cloudflare R2 / S3 |
| `SENTRY_DSN` | Production error tracking |
| `DJANGO_MIGRATE` / `DJANGO_COLLECTSTATIC` | `1` = run on container start |

---

## Conventions

- **Base models:** every model extends `TimeStampedModel`. Anything exposed in URLs or the
  API extends `PublicIdModel` and is referenced by its UUID, never the integer id.
- **Money:** prices are always `MoneyField` (amount + currency), never plain decimals.
- **Translations:** customer-facing text fields are registered with modeltranslation
  (`name_en`, `name_ar`).
- **Background work:** slow tasks (WhatsApp/email notifications, image processing,
  syncing) run as Celery tasks, never inside a request.
- **API:** each app has an `api.py` with a Ninja `Router`, mounted in `reboot/api.py`
  under `/api/v1/`.
- **Code style:** ruff (lint + format), line length 100.

---

## Troubleshooting

**`permission denied while trying to connect to the Docker daemon socket`**
Your user isn't in the `docker` group yet: `sudo usermod -aG docker $USER`, then close and
reopen the terminal (or `wsl --shutdown` from PowerShell).

**`Cannot connect to the Docker daemon`**
Docker isn't running: `sudo systemctl start docker`. If `systemctl` fails, systemd isn't
enabled. Repeat step 2.

**`port is already allocated` (5432, 6379 or 8000)**
Another program is using the port, for example a Postgres in another WSL distro (all
distros share the same network). Stop it, or change the left-hand port in
`docker-compose.yml`, e.g. `"5433:5432"`.

**`/app/docker/entrypoint.sh: not found` or `\r` errors**
The file got Windows line endings. The repo's `.gitattributes` forces LF. Re-clone inside
WSL (not in Windows) or run `git add --renormalize . && git checkout -- .`.

**Very slow builds or file watching**
The project is under `/mnt/c/...`. Move it to `~/projects/` (step 5).

**Start over with an empty database**
`docker compose down -v` deletes the Postgres volume, then `make up` and `make superuser`.

**Changed `pyproject.toml` but the package is missing**
Rebuild the images: `docker compose build && make up`.

---

## Roadmap

1. **markets**: country, currency, delivery zones and fees
2. **catalog**: brands, laptop models & specs, individual units (serial, grade A/B/C,
   battery health, photos), accessories, compatibility
3. **cart & orders**: guest checkout, order status flow
4. **payments**: one `PaymentProvider` interface for cash on delivery, OMT, Whish, then
   card gateways
5. **tradeins**: trade-in requests with photos, quotes and inspection
6. **notifications**: WhatsApp Business and email
7. **storefront**: Next.js (English / Arabic, RTL) consuming this API
