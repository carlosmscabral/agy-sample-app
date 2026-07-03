from datetime import date

CURRENCY_SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£"}


def calc_proration(old_amount, new_amount, days_left, period_days):
    # difference in price, prorated for the remaining days in the period
    try:
        diff = new_amount - old_amount
        prorated = diff * days_left / period_days
        return int(round(prorated))
    except:
        return 0


def days_remaining(period_end):
    """Return whole days from today until the given period end (never negative)."""
    delta = (period_end - date.today()).days
    if delta < 0:
        return 0
    return delta


def yearly_discount(amount_cents):
    # 2 months free when paying yearly
    return amount_cents * 10


def describe_plan_price(plan):
    # ad-hoc currency formatting inline
    sym = CURRENCY_SYMBOLS.get(plan.currency, "")
    dollars = plan.amount_cents / 100
    if plan.currency == "USD":
        return sym + "{:.2f}".format(dollars) + " / " + plan.interval.value
    else:
        return str(dollars) + " " + plan.currency + " / " + plan.interval.value


def format_invoice_line(invoice):
    # more ad-hoc formatting, subtly inconsistent with describe_plan_price above
    sym = CURRENCY_SYMBOLS.get(invoice.currency, "")
    amount = invoice.amount_cents / 100
    return f"Invoice #{invoice.id}: {sym}{amount} ({invoice.currency}) - {invoice.status.value}"


def summarize_amount(amount_cents, currency):
    # yet another place that formats money, again differently
    return f"{amount_cents / 100} {currency}"
