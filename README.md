# PETALS

**A gentle habit tracker for building a steadier daily rhythm.**

PETALS is a personal habit tracking application built as a full stack portfolio project. It gives each account a private place to manage small recurring habits, record daily completions, and review progress across the week. Its calm, botanical interface is designed to make consistency feel approachable: focus on one small step at a time.

## Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Application architecture](#application-architecture)
- [Installation and setup](#installation-and-setup)
- [API](#api)
- [Testing](#testing)
- [Design system](#design-system)
- [Future improvements](#future-improvements)
- [Author](#author)

## Features

- **Account access:** create an account, sign in with JWT authentication, refresh access tokens, and log out.
- **Personal habit list:** each new account starts with six suggested habits. Add, edit, and delete habits, with user-specific access enforced by the API.
- **Daily check-ins:** mark a habit complete for a selected day and change or remove its completion record.
- **Progress at a glance:** view the number and percentage of habits completed today, plus daily completion percentages for Monday through Sunday.
- **Responsive interface:** the dashboard and account pages use the same responsive visual system and are served by Django.
- **Settings view:** review the signed-in account details in the dashboard settings dialog.

## Screenshots

There are no screenshots included in the repository yet. This section can be updated when project screenshots are added.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python | Backend language |
| Django | Application configuration, page delivery, and server-side framework |
| Django REST Framework | JSON API, serializers, permissions, and viewsets |
| Simple JWT | Access and refresh token authentication |
| SQLite | Local relational database |
| HTML templates | Dashboard, login, and registration pages rendered by Django |
| CSS | Responsive layout and PETALS design system |
| Vanilla JavaScript | Browser interactions and `fetch()` API communication |

The frontend is served from the same Django origin as the API. No separate frontend development server or JavaScript framework is used.

## Project structure

```text
petals/
├── README.md
├── .gitignore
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
    │   └── lily.svg
    ├── css/
    │   └── app.css
    └── js/
        ├── api.js
        ├── auth.js
        └── dashboard.js
```

`backend/config` contains Django settings and top-level URL routing. `backend/habits` contains the habit domain, API, default-habit setup, and database migrations. `frontend` contains Django-served templates and their static assets.

## Application architecture

Django serves `frontend/index.html`, `login.html`, and `register.html` as templates, and exposes the files under `frontend` through Django's static files configuration. The browser scripts call same-origin `/api/` routes using `fetch()`. The API wrapper centralizes requests, attaches the JWT access token, attempts an access-token refresh after an expired-token response, and clears local tokens on logout or failed refresh.

The application uses SQLite and two main models:

- **Habit** belongs to a Django user and stores its title, description, category, icon, color, creation time, and active state. A database constraint prevents a user from having two habits with the same title.
- **HabitCompletion** belongs to a habit and records a date and completion state. A database constraint prevents duplicate records for the same habit and date.

Registration creates the six suggested habits using an idempotent `get_or_create` routine. Habit and completion querysets are scoped to the authenticated user. Dashboard totals and weekly percentages are calculated from persisted completion records for the requested date and its Monday-to-Sunday week.

JWTs are stored in browser local storage for this local MVP. The backend configures 15-minute access tokens and 7-day refresh tokens with refresh-token rotation and blacklisting. For a production deployment, token storage and deployment security settings should be reviewed for the hosting environment.

## Installation and setup

### Requirements

- macOS with Python 3.10 or newer
- `pip`
- Node.js only if you want to run the JavaScript syntax checks

### 1. Get the project and create a virtual environment

From the project directory:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure the environment

Create a local environment file from the safe example:

```bash
cp .env.example .env
```

Set `DJANGO_SECRET_KEY` in `backend/.env` to a private random value. One way to generate one on macOS is:

```bash
python -c 'import secrets; print(secrets.token_urlsafe(48))'
```

The example enables Django debug mode for local development and allows `127.0.0.1` and `localhost`. Do not commit `backend/.env`.

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver 127.0.0.1:8000
```

Open **<http://127.0.0.1:8000/>**. Django serves the dashboard, account pages, API, CSS, JavaScript, and lily SVG from this address. Registration is at `/register.html`; login is at `/login.html`.

## API

All API routes are under `/api/`. Unless noted, routes require a valid JWT access token in the `Authorization: Bearer <access-token>` header.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/auth/register/` | Create an account and return access/refresh tokens; also creates its six default habits. |
| `POST` | `/api/auth/token/` | Exchange username and password for JWTs. |
| `POST` | `/api/auth/token/refresh/` | Refresh an access token. |
| `POST` | `/api/auth/logout/` | Blacklist the supplied refresh token. |
| `GET` | `/api/auth/me/` | Return the authenticated user's account details. |
| `GET` | `/api/habits/` | List the current user's active habits. |
| `POST` | `/api/habits/` | Create a habit for the current user. |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/habits/{id}/` | Retrieve, replace, update, or delete one of the current user's habits. |
| `GET` | `/api/completions/` | List the current user's completion records. |
| `POST` | `/api/completions/` | Record a completion for one of the current user's habits. |
| `GET`, `PATCH`, `DELETE` | `/api/completions/{id}/` | Retrieve, update, or delete one of the current user's completion records. |
| `GET` | `/api/dashboard/` | Return daily and weekly habit totals and completion percentages. |

The dashboard accepts an optional ISO date query parameter, for example `/api/dashboard/?date=2026-12-14`. The weekly window starts on Monday and ends on Sunday for that date.

## Testing

From `backend/`, activate the virtual environment and run:

```bash
python manage.py check
python manage.py test
node --check ../frontend/js/api.js
node --check ../frontend/js/auth.js
node --check ../frontend/js/dashboard.js
```

Verified during documentation preparation: Django system checks passed, all **11 backend tests passed**, and all three JavaScript syntax checks completed successfully. The tests cover default-habit initialization, registration and JWT flows, per-user access, habit and completion operations, dashboard calculations, and Django page/static-file configuration.

## Design system

PETALS uses a warm Vanilla Pistachio palette with muted rose accents. Vanilla provides the main page surfaces, pistachio supports cards and progress areas, muted pink highlights primary actions and completion states, and deep sage anchors navigation and botanical details.

| Color | Hex | Role |
| --- | --- | --- |
| Vanilla Cream | `#FFF9F0` | Main page background and large surfaces |
| Soft Vanilla | `#F8F0E3` | Secondary light surfaces |
| Pistachio | `#C6C9A5` | Secondary cards and progress backgrounds |
| Deep Sage | `#858B69` | Sidebar, navigation, and icons |
| Muted Pink | `#D9A6A6` | Primary actions, selected and completion accents |
| Rosewood | `#A96F75` | Deeper pink details and emphasis |
| Cocoa | `#62534B` | Main text |
| Soft Taupe | `#A99A8B` | Secondary text |

The interface pairs serif display headings with sans-serif body text, rounded cards, restrained shadows, and a small lily SVG mark.

## Future improvements

These are ideas for future development, not features currently included:

- Add screenshots and a short product walkthrough.
- Add password reset and email verification flows.
- Improve deployment configuration, security headers, and production database support.
- Add reminders or optional habit scheduling.
- Add longer-range progress summaries and data export.

## Author

PETALS is presented as a personal software development portfolio project.
