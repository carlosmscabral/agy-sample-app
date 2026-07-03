"""Pydantic models for the subscription-billing domain.

This module is intentionally the "clean" reference: every model is fully typed,
documented, and uses enums/validators where appropriate.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, field_validator


class BillingInterval(str, Enum):
    """How often a plan is billed."""

    MONTHLY = "monthly"
    YEARLY = "yearly"


class SubscriptionStatus(str, Enum):
    """Lifecycle status of a subscription."""

    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"


class InvoiceStatus(str, Enum):
    """Payment status of an invoice."""

    OPEN = "open"
    PAID = "paid"
    VOID = "void"


class User(BaseModel):
    """A customer that can hold subscriptions."""

    id: int = Field(..., ge=1, description="Unique user identifier.")
    email: EmailStr = Field(..., description="Contact and login email.")
    full_name: str = Field(..., min_length=1, max_length=120)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Plan(BaseModel):
    """A purchasable pricing plan."""

    id: int = Field(..., ge=1, description="Unique plan identifier.")
    code: str = Field(..., pattern=r"^[a-z0-9_]+$", description="Machine slug.")
    name: str = Field(..., min_length=1, max_length=80)
    amount_cents: int = Field(..., ge=0, description="Price in the smallest currency unit.")
    currency: str = Field(..., min_length=3, max_length=3, description="ISO 4217 code.")
    interval: BillingInterval = Field(default=BillingInterval.MONTHLY)

    @field_validator("currency")
    @classmethod
    def _uppercase_currency(cls, value: str) -> str:
        """Normalize the ISO currency code to uppercase."""
        return value.upper()


class Subscription(BaseModel):
    """A user's active enrollment in a plan."""

    id: int = Field(..., ge=1)
    user_id: int = Field(..., ge=1)
    plan_id: int = Field(..., ge=1)
    status: SubscriptionStatus = Field(default=SubscriptionStatus.ACTIVE)
    started_on: date = Field(default_factory=date.today)
    current_period_end: date = Field(...)


class Invoice(BaseModel):
    """A single charge issued against a subscription."""

    id: int = Field(..., ge=1)
    subscription_id: int = Field(..., ge=1)
    amount_cents: int = Field(..., ge=0)
    currency: str = Field(..., min_length=3, max_length=3)
    status: InvoiceStatus = Field(default=InvoiceStatus.OPEN)
    issued_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("currency")
    @classmethod
    def _uppercase_currency(cls, value: str) -> str:
        """Normalize the ISO currency code to uppercase."""
        return value.upper()


class SubscriptionCreateRequest(BaseModel):
    """Payload for creating a subscription."""

    user_id: int = Field(..., ge=1)
    plan_code: str = Field(..., min_length=1)


class PlanChangeRequest(BaseModel):
    """Payload for switching a subscription to a different plan."""

    new_plan_code: str = Field(..., min_length=1)
