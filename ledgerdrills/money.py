"""Money helpers. All amounts are Decimal rands rounded to cents."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(value) -> Decimal:
    """Round any number to cents (half up)."""
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def parse_money(text: str | None) -> Decimal | None:
    """Parse learner input such as 'R 12 500,50', '12,500.50', '(300)' or '33,33%'.

    Returns None for blank or unreadable input. Brackets mean negative.
    A single comma followed by one or two digits is read as a decimal comma (1,5 is 1.5).
    A percent sign at the end is allowed, so '33,33%' reads as 33.33, the same as '33,33'.
    """
    if text is None:
        return None
    s = str(text).strip().upper().replace("R", "").replace(" ", "").replace("\u00a0", "")
    if s.endswith("%"):
        s = s[:-1]
    if not s:
        return None
    negative = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    if s.startswith("-"):
        negative, s = True, s[1:]
    if s.count(",") == 1 and "." not in s and len(s.split(",")[1]) in (1, 2):
        s = s.replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        value = money(Decimal(s))
    except (InvalidOperation, ValueError):
        return None
    return -value if negative else value


def fmt(value: Decimal | None) -> str:
    """Format as SA-style rands: 'R12 500,50'."""
    if value is None:
        return ""
    sign = "-" if value < 0 else ""
    whole, cents = f"{abs(money(value)):.2f}".split(".")
    groups = []
    while whole:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    return f"{sign}R{' '.join(groups)},{cents}"
