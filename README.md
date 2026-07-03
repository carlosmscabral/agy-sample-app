# agy-sample-app

A small but realistic **subscription-billing SaaS API** built with FastAPI. It
models users, pricing plans, subscriptions, and invoices, with simple API-key
auth and an in-memory data store seeded at startup.

This project is a sandbox codebase for a hands-on CLI workshop.

## Requirements

- Python >= 3.10

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

Then open the interactive docs at http://127.0.0.1:8000/docs.

## Authentication

Every endpoint except `GET /` requires an `X-API-Key` header. The key is read
from the `API_KEY` environment variable, with a development fallback when unset.

```bash
export API_KEY="your-key"
curl -H "X-API-Key: $API_KEY" http://127.0.0.1:8000/plans
```

## Endpoints

| Method | Path                                   | Auth | Description                                             |
| ------ | -------------------------------------- | ---- | ------------------------------------------------------- |
| GET    | `/`                                    | No   | Service descriptor (counts of plans and users).        |
| GET    | `/users`                               | Yes  | List all users.                                         |
| GET    | `/plans`                               | Yes  | List plans with a human-readable price string.         |
| POST   | `/subscriptions`                       | Yes  | Create a subscription and its first invoice.           |
| GET    | `/subscriptions/{subscription_id}`     | Yes  | Fetch a single subscription.                            |
| POST   | `/subscriptions/{subscription_id}/change-plan` | Yes | Switch plans; issues a prorated adjustment invoice. |
| GET    | `/invoices`                            | Yes  | List invoices with a formatted summary line.           |

## Tests

```bash
pip install -r requirements.txt
python -m pytest -q
```

## Project layout

```
app/
  main.py       FastAPI app + all routes
  models.py     Pydantic models (User, Plan, Subscription, Invoice)
  database.py   In-memory store with seed data
  billing.py    Pricing / proration / currency logic
  auth.py       API-key dependency
tests/
  test_main.py  TestClient-based tests
```
