"""In-memory data store with seed data.

A real deployment would swap this for a proper database; for the workshop it is a
set of module-level dicts keyed by id, plus a couple of tiny id sequences.
"""

from __future__ import annotations

from datetime import date, datetime

from app.models import (
    BillingInterval,
    Invoice,
    InvoiceStatus,
    Plan,
    Subscription,
    SubscriptionStatus,
    User,
)

users: dict[int, User] = {}
plans: dict[int, Plan] = {}
subscriptions: dict[int, Subscription] = {}
invoices: dict[int, Invoice] = {}

_sequences: dict[str, int] = {
    "user": 0,
    "plan": 0,
    "subscription": 0,
    "invoice": 0,
}


def next_id(entity: str) -> int:
    """Return the next monotonic id for the given entity name."""
    _sequences[entity] += 1
    return _sequences[entity]


def _seed() -> None:
    """Populate the store with a small, coherent dataset."""
    users.clear()
    plans.clear()
    subscriptions.clear()
    invoices.clear()
    for key in _sequences:
        _sequences[key] = 0

    u1 = User(id=next_id("user"), email="ada@example.com", full_name="Ada Lovelace")
    u2 = User(id=next_id("user"), email="grace@example.com", full_name="Grace Hopper")
    users[u1.id] = u1
    users[u2.id] = u2

    p_basic = Plan(
        id=next_id("plan"),
        code="basic",
        name="Basic",
        amount_cents=900,
        currency="USD",
        interval=BillingInterval.MONTHLY,
    )
    p_pro = Plan(
        id=next_id("plan"),
        code="pro",
        name="Pro",
        amount_cents=2900,
        currency="USD",
        interval=BillingInterval.MONTHLY,
    )
    p_pro_eur = Plan(
        id=next_id("plan"),
        code="pro_eur",
        name="Pro (EUR)",
        amount_cents=2700,
        currency="EUR",
        interval=BillingInterval.MONTHLY,
    )
    for plan in (p_basic, p_pro, p_pro_eur):
        plans[plan.id] = plan

    sub = Subscription(
        id=next_id("subscription"),
        user_id=u1.id,
        plan_id=p_basic.id,
        status=SubscriptionStatus.ACTIVE,
        started_on=date(2026, 1, 1),
        current_period_end=date(2026, 8, 1),
    )
    subscriptions[sub.id] = sub

    inv = Invoice(
        id=next_id("invoice"),
        subscription_id=sub.id,
        amount_cents=p_basic.amount_cents,
        currency=p_basic.currency,
        status=InvoiceStatus.PAID,
        issued_at=datetime(2026, 1, 1, 12, 0, 0),
    )
    invoices[inv.id] = inv


def get_plan_by_code(code: str) -> Plan | None:
    """Look up a plan by its machine code, or return None."""
    for plan in plans.values():
        if plan.code == code:
            return plan
    return None


_seed()
