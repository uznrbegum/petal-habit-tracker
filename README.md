<div align="center">

# PETAL

### Small habits. Big changes.

A calm, personal space to build daily routines, check in on small wins, and see your progress grow across the week.

[![Python](https://img.shields.io/badge/Python-3.10%2B-62534B?style=flat-square&logo=python&logoColor=FFF9F0)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.1%2B-858B69?style=flat-square&logo=django&logoColor=FFF9F0)](https://www.djangoproject.com/)
[![Django REST Framework](https://img.shields.io/badge/API-Django%20REST-A96F75?style=flat-square)](https://www.django-rest-framework.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-C6C9A5?style=flat-square&logo=sqlite&logoColor=62534B)](https://www.sqlite.org/)
[![Vanilla JavaScript](https://img.shields.io/badge/Frontend-Vanilla%20JavaScript-D9A6A6?style=flat-square&logo=javascript&logoColor=62534B)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)

</div>

<p align="center">
  <img src="docs/screenshots/petal-dashboard.png" alt="PETAL dashboard showing daily habits and weekly progress" width="100%">
</p>

<p align="center"><em>Your space to grow, one habit at a time.</em></p>

---

## Contents

- [Features](#features)
- [Technology stack](#technology-stack)
- [Development Journey & Key Improvements](#development-journey--key-improvements)
- [Application architecture](#application-architecture)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [API overview](#api-overview)
- [Design system](#design-system)
- [Verification](#verification)
- [Future improvements](#future-improvements)

## Features

- **Personal accounts:** register, sign in, refresh JWT access tokens, and log out.
- **Private habit lists:** each new account receives six starter habits; create, edit, and delete habits within your own account.
- **Daily check-ins:** complete a habit for the selected day, with completion data saved in the database.
- **Daily overview:** see completed and active habit counts, a completion percentage, and a circular progress indicator.
- **Weekly progress:** review Monday-to-Sunday completion percentages and a weekly average.
- **Account settings:** view the signed-in account details in a dashboard dialog.
- **Responsive navigation and layout:** Django-served dashboard, login, and registration pages adapt to smaller screens.

## Technology stack

| Area | Technologies |
| --- | --- |
| Backend | Python, Django, Django REST Framework, Simple JWT |
| Frontend | Django HTML templates, CSS, vanilla JavaScript, Fetch API |
| Database | SQLite |
| Configuration | Environment variables via `python-dotenv`; `django-cors-headers` for configured cross-origin requests |
| Testing | Django test framework; Node.js for optional JavaScript syntax checks |

The frontend and API share one Django origin. There is no separate frontend development server or frontend framework.

## Development Journey & Key Improvements

The repository history is short, so the distinction between committed milestones and current local work is important.

1. **Full-stack foundation — `cd5d671` (`Prepare PETALS portfolio documentation`).** The initial project commit introduced the Django project and habits app, SQLite-backed models and migrations, JWT registration and login endpoints, REST viewsets, templates, static assets, and backend tests. This established one application boundary: Django serves the pages and the API, while browser JavaScript handles interaction.
2. **Brand and palette pass — `789e30f` (`Align PETAL branding and visual palette`).** The next commit aligned the visible project name and account copy with PETAL, revised the shared visual palette, and updated the existing templates and frontend styling together. Keeping colors in shared CSS variables made later visual iteration easier to manage consistently.
3. **Current worktree redesign — uncommitted changes.** The current local CSS replaces the earlier compact layout with a more spacious, responsive dashboard: a floating rounded sidebar, clearer typographic hierarchy, roomier habit cards, and a blush-led set of design tokens. The dashboard markup now uses a photographic hero asset and includes a caption. These are observations about the present working tree; they are not represented as committed history.

Several implementation choices support the product beyond its appearance:

- **Per-user data boundaries:** habit and completion queries are filtered through the authenticated user. Completion serializers also reject habits owned by someone else.
- **Database-level integrity:** unique constraints prevent duplicate habit titles per user and duplicate completion rows per habit and date.
- **Idempotent onboarding:** default habits are created with `get_or_create`, so registration initializes a useful dashboard without duplicating starter records.
- **Real progress calculations:** the dashboard endpoint derives daily and weekly counts from saved completion rows, using the selected date’s Monday-to-Sunday week.
- **Separated browser responsibilities:** `api.js` handles authenticated requests and token refresh; `auth.js` handles account forms; `dashboard.js` renders dashboard data and wires habit actions.

## Application architecture

```mermaid
flowchart LR
    U[User] --> B[Browser]
    B -->|Page request| DJ[Django application]
    DJ --> URL[config/urls.py]
    URL -->|/, login.html, register.html| T[HTML templates]
    URL -->|/api/*| HURL[habits/urls.py]
    DJ --> SF[Static files]
    T -->|HTML, CSS, SVG, JavaScript| B
    B -->|fetch + JWT| HURL
    HURL --> V[DRF views and viewsets]
    V --> S[Serializers and registration defaults]
    S --> M[Habit and HabitCompletion models]
    M --> DB[(SQLite)]
    DB --> M
    V -->|JSON response| B
```

A page request is routed by Django to a template, with CSS, JavaScript, and the lily SVG served from the configured static directory. The browser scripts send same-origin `fetch()` requests to the REST routes. DRF views enforce authentication and user-scoped querysets, serializers validate input, and Django models read or write SQLite records. Dashboard values are calculated from those stored records and returned as JSON.

## Project structure

```text
petal-habit-tracker/
├── README.md
├── .gitignore
├── docs/
│   └── screenshots/
│       └── petal-dashboard.png
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/
│   │   ├── settings.py
│   │   └── urls.py
│   └── habits/
│       ├── defaults.py
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       ├── tests.py
│       └── migrations/
└── frontend/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── assets/
    │   ├── lily.svg
    │   └── petal-hero.jpeg
    ├── css/app.css
    └── js/
        ├── api.js
        ├── auth.js
        └── dashboard.js
```

`backend/config` configures Django, templates, SQLite, static files, and top-level routes. `backend/habits` contains the data models, API, onboarding defaults, migrations, and tests. `frontend` holds the templates and the CSS, JavaScript, and visual assets Django serves. The local virtual environment, `.env`, and SQLite database are excluded from Git.

## Getting started

### Requirements

- Python 3.10 or newer
- `pip`
- Node.js only if you want to run the optional JavaScript syntax checks

### 1. Clone the repository

```bash
git clone https://github.com/uznrbegum/petal-habit-tracker.git
cd petal-habit-tracker/backend
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate it with `\.venv\Scripts\Activate.ps1`.

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure local environment variables

```bash
cp .env.example .env
```

Set `DJANGO_SECRET_KEY` in `backend/.env` to a private random value. For example:

```bash
python -c 'import secrets; print(secrets.token_urlsafe(48))'
```

The example file enables Django debug mode for local development and allows `127.0.0.1` and `localhost`. Keep the real `.env` file private. `DJANGO_CORS_ALLOWED_ORIGINS` is optional; the standard setup serves frontend and API from the same origin.

| Variable | Purpose | Example default |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Django signing key | Replace-me placeholder |
| `DJANGO_DEBUG` | Local debug mode | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated permitted hosts | `127.0.0.1,localhost` |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Optional allowed browser origins | Local port `5500` origins in settings |

### 5. Apply migrations and run the server

```bash
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Open **<http://127.0.0.1:8000/>**. Login and registration are at `/login.html` and `/register.html`.

## API overview

All endpoints are under `/api/`. Registration, token login, and token refresh are public. The remaining routes require a JWT access token in the `Authorization: Bearer <access-token>` header.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/auth/register/` | Create an account, return JWTs, and initialize starter habits |
| `POST` | `/api/auth/token/` | Sign in and obtain JWTs |
| `POST` | `/api/auth/token/refresh/` | Refresh an access token |
| `POST` | `/api/auth/logout/` | Blacklist the submitted refresh token |
| `GET` | `/api/auth/me/` | Read the authenticated user profile |
| `GET`, `POST` | `/api/habits/` | List or create the current user’s active habits |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/habits/{id}/` | Read, update, or delete one of the current user’s habits |
| `GET`, `POST` | `/api/completions/` | List completion records or record a check-in |
| `GET`, `PATCH`, `DELETE` | `/api/completions/{id}/` | Read, update, or remove a completion record |
| `GET` | `/api/dashboard/` | Return daily habits and daily/weekly progress |

The dashboard accepts an optional ISO date, for example `/api/dashboard/?date=YYYY-MM-DD`. Weekly figures cover Monday through Sunday for that date.

## Design system

The current stylesheet defines the palette as CSS variables and combines warm neutrals with soft botanical green and blush accents. Serif display type contrasts with sans-serif interface text; rounded surfaces, subtle shadows, and a small lily SVG carry the visual identity.

| Token | Current value | Use |
| --- | --- | --- |
| Soft white | `#FFFCFA` | Main background |
| Cream white | `#F7F2F0` | Warm secondary surfaces |
| Pale pistachio | `#E9EEE5` | Botanical and progress details |
| Soft green | `#DDE6D9` | Supporting green accents |
| Petal pink | `#E8C8CE` | Selected states and habit accents |
| Dusty rose | `#B9828E` | Actions and emphasis |
| Deep rose | `#98616F` | Deeper rose details |
| Warm cocoa | `#554945` | Main text |
| Soft taupe | `#82736E` | Supporting text |

## Verification

Verified during this documentation update:

- `python manage.py check` — passed with no issues.
- `python manage.py test` — all 11 backend tests passed.
- `node --check` for `api.js`, `auth.js`, and `dashboard.js` — passed.
- The dashboard screenshot was captured from the running Django application in a desktop browser; it shows the current dashboard layout and database-backed progress.

Run the checks from `backend/` with the virtual environment activated:

```bash
python manage.py check
python manage.py test
node --check ../frontend/js/api.js
node --check ../frontend/js/auth.js
node --check ../frontend/js/dashboard.js
```

## Future improvements

Possible next steps, not current features:

- Add password reset and email verification.
- Review token storage and deployment security for a production environment.
- Add optional habit schedules, reminders, and longer-range progress summaries.
- Add a production database and deployment configuration.

---

<div align="center"><sub>Built as a personal full-stack software development project.</sub></div>
