# Splitwise Lite

![CI](https://github.com/Hemantraj12/splitwise-lite/actions/workflows/ci.yml/badge.svg)

A small app for sharing costs with flatmates or friends. You make a group, add people, write down who paid for what, and it tells you who owes whom and the fewest payments needed to settle up.

Backend is Django REST Framework, frontend is Angular. I built it because in my student flat we kept a messy spreadsheet for groceries, and also because I wanted a full-stack project with Python on the backend (my other projects are mostly Java/Spring Boot).

## Stack

**Backend:** Python 3.12, Django, Django REST Framework, token authentication, PostgreSQL (SQLite for local dev)

**Frontend:** Angular (standalone components, signals, new `@if`/`@for` control flow), HttpClient with an auth interceptor, Vitest

**Other:** Docker + docker-compose (Postgres, Gunicorn, Nginx), GitHub Actions, Ruff

## Features

- Sign up / log in with a token
- Create groups and add members by username (you only see groups you are in)
- Add expenses: who paid and who shares it. Split equally, leftover cents are handled so the shares always add up exactly
- Balances for each person and a list of suggested payments to settle everything
- Validation: amount must be positive, payer and participants must be in the group

## How the settle-up works

Every expense adds the full amount to the payer and subtracts each person's share. Then people who owe money are matched with people who are owed money, biggest amounts first, until everything is zero. It's a greedy approach, simple and good enough for a group of friends.

## Run it

With Docker:

```bash
docker compose up --build
```

Open http://localhost:8080

Without Docker:

```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

cd ../frontend
npm install
npm start        # http://localhost:4200, /api is proxied to Django
```

## API

| Method | URL | |
|---|---|---|
| POST | `/api/auth/register/` | create account |
| POST | `/api/auth/login/` | get token |
| GET / POST | `/api/groups/` | my groups / create group |
| GET | `/api/groups/{id}/` | group with members |
| POST | `/api/groups/{id}/members/` | add member `{"username": "bob"}` |
| GET / POST | `/api/groups/{id}/expenses/` | list / add expense |
| GET | `/api/groups/{id}/balances/` | balances and suggested payments |

Send the token as `Authorization: Token <token>`.

## Tests

```bash
cd backend && python manage.py test     # 11 tests: splitting, settle-up, API permissions and validation
cd frontend && npx ng test               # component tests with HttpTestingController
```

GitHub Actions runs both on every push (backend tests against PostgreSQL).

## Next steps

- uneven splits (by percentage or exact amounts)
- currency per group
- mark a settlement as paid
