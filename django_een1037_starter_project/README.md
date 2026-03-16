# THE COFFEE CUP — Django Web Application

EEN1037 Web Application Development — Assignment 2

---

## Overview

A Django-based coffee shop web application featuring menu browsing, online ordering, user accounts, and a staff management interface. Runs as a Docker Compose stack with Django + PostgreSQL.

---

## Requirements

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Compose)
- No Python or database installation needed — everything runs inside containers

---

## Quick Start (Docker — Recommended)

```bash
# 1. Clone / unzip the project, then enter the project folder
cd django_een1037_starter_project

# 2. Build and start all containers (Django + PostgreSQL)
docker compose up --build

# 3. Open the app in your browser
#    http://localhost:8000
```

On **first run** the entrypoint script automatically:
1. Runs all database migrations
2. Loads seed fixture data (categories, menu items, sample users)
3. Creates the `admin` superuser account

Subsequent runs skip the fixture load and go straight to the server.

To stop the stack press `Ctrl+C`, then run:
```bash
docker compose down
```

---

## Default Accounts

| Username | Password | Role |
|----------|----------|------|
| `admin`  | `admin`  | Superuser / Staff |
| `testuser` | `admin` | Regular user |

> Staff accounts can also be created via the Django Admin UI at `http://localhost:8000/admin/`.

---

## Database Credentials (PostgreSQL)

| Setting | Value |
|---------|-------|
| Host | `localhost` |
| Port | `5432` |
| Database | `myappdb` |
| Username | `myappdbuser` |
| Password | `myappdbpass` |

Connect with DBeaver or any PostgreSQL client using the credentials above.

---

## Running Without Docker (Development)

If you want to run without Docker (uses SQLite locally):

```bash
cd django_een1037_starter_project

# Install dependencies
pip install -r requirements-dev.txt

# Run migrations
python manage.py migrate

# Load seed data
python manage.py loaddata --all

# Create a superuser
python manage.py createsuperuser

# Start the dev server
python manage.py runserver
```

Then open `http://localhost:8000`.

---

## Project Structure

```
django_een1037_starter_project/
├── mysite/                  # Django project settings and URL root
│   ├── settings.py          # Configuration (DB, static files, auth)
│   └── urls.py              # Root URL configuration
├── myapp/                   # Main application
│   ├── models.py            # Database models (6 custom tables)
│   ├── views.py             # View functions for all pages
│   ├── forms.py             # Form classes with server-side validation
│   ├── urls.py              # App URL patterns
│   ├── admin.py             # Django Admin registrations
│   ├── migrations/          # Database migration files
│   ├── templates/myapp/     # HTML templates (extends base.html)
│   ├── static/myapp/        # CSS and JS static files
│   └── fixtures/            # Seed data (JSON) loaded on first run
├── Dockerfile               # Container build instructions
├── docker-compose.yml       # Docker Compose stack definition
├── docker_entrypoint.sh     # Container startup script
└── requirements.txt         # Python dependencies
```

---

## Key URLs

| URL | Description | Access |
|-----|-------------|--------|
| `/` | Homepage | Public |
| `/menu/` | Full menu by category | Public |
| `/menu/add/` | Add menu item | Staff only |
| `/orders/place/` | Place a new order | Login required |
| `/orders/` | View orders | Login required |
| `/register/` | Create an account | Public |
| `/login/` | Log in | Public |
| `/blogposts/` | Blog posts | Public |
| `/admin/` | Django Admin UI | Staff only |

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | SQLite (local) | PostgreSQL URL in Docker |
| `DJANGO_SUPERUSER_USERNAME` | `admin` | Auto-created superuser |
| `DJANGO_SUPERUSER_PASSWORD` | `admin` | Auto-created superuser password |
| `DJANGO_SUPERUSER_EMAIL` | `admin@localhost` | Auto-created superuser email |
