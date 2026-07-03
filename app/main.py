"""FastAPI application for the subscription-billing API.

All routes live here. Some handlers are intentionally doing a lot at once; this is
the file learners will refactor during the workshop.
"""

from __future__ import annotations

from datetime import date, timedelta

from fastapi import Depends, FastAPI, HTTPException

from app import billing, database
from app.auth import require_api_key
from app.models import (
    Invoice,
    InvoiceStatus,
    PlanChangeRequest,
    Subscription,
    SubscriptionCreateRequest,
    SubscriptionStatus,
)

app = FastAPI(
    title="agy-sample-app",
    description="A small subscription-billing SaaS API.",
    version="0.1.0",
)


@app.get("/")
def root():
    """Return a tiny service descriptor."""
    return {
        "service": "agy-sample-app",
        "description": "Subscription billing API",
        "plans": len(database.plans),
        "users": len(database.users),
    }


@app.get("/users")
def list_users(_: str = Depends(require_api_key)):
    """List all users."""
    return list(database.users.values())


@app.get("/plans")
def list_plans(_: str = Depends(require_api_key)):
    """List all plans with a human-readable price string."""
    result = []
    for plan in database.plans.values():
        result.append(
            {
                "id": plan.id,
                "code": plan.code,
                "name": plan.name,
                "price": billing.describe_plan_price(plan),
            }
        )
    return result


@app.post("/subscriptions", status_code=201)
def create_subscription(
    payload: SubscriptionCreateRequest,
    _: str = Depends(require_api_key),
):
    # NOTE: this handler validates, applies business rules, creates the invoice,
    # and persists everything all in one place. It is deliberately doing too much.
    if payload.user_id not in database.users:
        raise HTTPException(status_code=404, detail="User not found")

    plan = database.get_plan_by_code(payload.plan_code)
    if plan is None:
        raise HTTPException(status_code=404, detail="Plan not found")

    for sub in database.subscriptions.values():
        if (
            sub.user_id == payload.user_id
            and sub.plan_id == plan.id
            and sub.status == SubscriptionStatus.ACTIVE
        ):
            raise HTTPException(
                status_code=409,
                detail="User already has an active subscription to this plan",
            )

    # figure out the billing period based on the plan interval
    if plan.interval.value == "yearly":
        period_end = date.today() + timedelta(days=365)
        charge_amount = billing.yearly_discount(plan.amount_cents)
    else:
        period_end = date.today() + timedelta(days=30)
        charge_amount = plan.amount_cents

    new_sub = Subscription(
        id=database.next_id("subscription"),
        user_id=payload.user_id,
        plan_id=plan.id,
        status=SubscriptionStatus.ACTIVE,
        started_on=date.today(),
        current_period_end=period_end,
    )
    database.subscriptions[new_sub.id] = new_sub

    invoice = Invoice(
        id=database.next_id("invoice"),
        subscription_id=new_sub.id,
        amount_cents=charge_amount,
        currency=plan.currency,
        status=InvoiceStatus.PAID,
    )
    database.invoices[invoice.id] = invoice

    # inline receipt string, formatted right here instead of via a shared helper
    sym = billing.CURRENCY_SYMBOLS.get(plan.currency, "")
    receipt = f"Charged {sym}{charge_amount / 100} to user {payload.user_id}"

    return {
        "subscription": new_sub,
        "invoice": invoice,
        "receipt": receipt,
    }


@app.get("/subscriptions/{subscription_id}")
def get_subscription(subscription_id: int, _: str = Depends(require_api_key)):
    """Fetch a single subscription by id."""
    sub = database.subscriptions.get(subscription_id)
    if sub is None:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return sub


@app.post("/subscriptions/{subscription_id}/change-plan")
def change_plan(
    subscription_id: int,
    payload: PlanChangeRequest,
    _: str = Depends(require_api_key),
):
    """Switch a subscription to a new plan and issue a prorated adjustment invoice."""
    sub = database.subscriptions.get(subscription_id)
    if sub is None:
        raise HTTPException(status_code=404, detail="Subscription not found")

    old_plan = database.plans.get(sub.plan_id)
    new_plan = database.get_plan_by_code(payload.new_plan_code)
    if new_plan is None:
        raise HTTPException(status_code=404, detail="Plan not found")

    days_left = billing.days_remaining(sub.current_period_end)
    proration = billing.calc_proration(
        old_plan.amount_cents, new_plan.amount_cents, days_left, 30
    )

    sub.plan_id = new_plan.id
    database.subscriptions[sub.id] = sub

    invoice = Invoice(
        id=database.next_id("invoice"),
        subscription_id=sub.id,
        amount_cents=max(proration, 0),
        currency=new_plan.currency,
        status=InvoiceStatus.OPEN,
    )
    database.invoices[invoice.id] = invoice

    return {
        "subscription": sub,
        "adjustment": billing.summarize_amount(proration, new_plan.currency),
        "invoice": invoice,
    }


@app.get("/invoices")
def list_invoices(_: str = Depends(require_api_key)):
    """List all invoices with a formatted single-line summary each."""
    return [
        {"invoice": inv, "line": billing.format_invoice_line(inv)}
        for inv in database.invoices.values()
    ]
