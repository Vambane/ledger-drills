"""Grade 11 partnership drill: appropriation of net profit between two partners."""
from __future__ import annotations

import random
from decimal import Decimal

from ..marking import FieldSpec, MarkResult, mark_fields
from ..money import fmt, money
from . import register
from .base import Question

PARTNERS = [
    ("Naledi", "Busi"), ("Themba", "Ayesha"), ("Johan", "Lindiwe"), ("Fatima", "Mandla"),
    ("Kabelo", "Chantal"), ("Nomsa", "Riaan"), ("Siyabonga", "Priya"),
]
BUSINESSES = ["Traders", "Auto Spares", "Catering", "Design Studio", "Pharmacy",
              "Bakery", "Building Supplies"]
# Financial year 1 March 2026 to 28 February 2027. (month text, months remaining)
INCREASE_MONTHS = [("1 June 2026", 9), ("1 July 2026", 8), ("1 September 2026", 6),
                   ("1 October 2026", 5), ("1 December 2026", 3), ("1 January 2027", 2)]
FIELDS = [
    ("interest_a", "Interest on capital: {a}"),
    ("interest_b", "Interest on capital: {b}"),
    ("total_primary", "Total salaries and interest on capital"),
    ("remaining_profit", "Remaining profit to be shared"),
    ("share_a", "Share of remaining profit: {a}"),
    ("share_b", "Share of remaining profit: {b}"),
]


def _get(values, key, model):
    v = values.get(key)
    return model if v is None else v


class PartnershipAppropriationDrill:
    id = "g11-partnership-appropriation"
    grade = 11
    paper = 1
    topic = "Partnerships"
    title = "Partnership: appropriation of net profit"

    def build(self, seed: int):
        rng = random.Random(seed)
        a, b = rng.choice(PARTNERS)
        if rng.random() < 0.5:
            a, b = b, a
        business = f"{a} & {b} {rng.choice(BUSINESSES)}"
        cap_a = rng.randrange(150_000, 600_001, 10_000)
        cap_b = rng.randrange(150_000, 600_001, 10_000)
        increaser = rng.choice("ab")
        extra = rng.randrange(24_000, 120_001, 12_000)
        when, months = rng.choice(INCREASE_MONTHS)
        rate = rng.randint(10, 15)
        ra, rb = rng.choice([(3, 2), (2, 1), (1, 1), (3, 1), (5, 3), (4, 3)])
        sal_a = rng.randrange(120_000, 360_001, 6_000)
        sal_b = rng.randrange(120_000, 360_001, 6_000)

        int_a = money(Decimal(cap_a) * rate / 100)
        int_b = money(Decimal(cap_b) * rate / 100)
        extra_int = money(Decimal(extra) * rate / 100 * months / 12)
        if increaser == "a":
            int_a += extra_int
        else:
            int_b += extra_int
        salaries = Decimal(sal_a + sal_b)
        total = salaries + int_a + int_b
        remaining = Decimal(rng.randrange(10, 101) * (ra + rb) * 1000)
        net = total + remaining
        share_a = money(remaining * ra / (ra + rb))
        share_b = remaining - share_a

        def c_total(v):
            return salaries + _get(v, "interest_a", int_a) + _get(v, "interest_b", int_b)

        def c_rem(v):
            return net - _get(v, "total_primary", total)

        def c_sa(v):
            return money(_get(v, "remaining_profit", remaining) * ra / (ra + rb))

        def c_sb(v):
            return money(_get(v, "remaining_profit", remaining) * rb / (ra + rb))

        labels = {k: t.format(a=a, b=b) for k, t in FIELDS}
        specs = [
            FieldSpec("interest_a", labels["interest_a"], int_a),
            FieldSpec("interest_b", labels["interest_b"], int_b),
            FieldSpec("total_primary", labels["total_primary"], total, compute=c_total),
            FieldSpec("remaining_profit", labels["remaining_profit"], remaining, compute=c_rem),
            FieldSpec("share_a", labels["share_a"], share_a, compute=c_sa),
            FieldSpec("share_b", labels["share_b"], share_b, compute=c_sb),
        ]
        inc_name = a if increaser == "a" else b
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
            paper=self.paper, topic=self.topic,
            instructions=(f"{business} is a partnership. Its financial year ended on "
                          "28 February 2027. Calculate the amounts below for the "
                          "Appropriation account. Round to the nearest cent."),
            facts=[
                ("Net profit for the year", fmt(net)),
                (f"Capital: {a} (1 March 2026)", fmt(Decimal(cap_a))),
                (f"Capital: {b} (1 March 2026)", fmt(Decimal(cap_b))),
                ("Additional capital", f"{inc_name} increased capital by {fmt(Decimal(extra))} "
                                       f"on {when}"),
                ("Interest on capital", f"{rate}% p.a."),
                (f"Salary: {a}", fmt(Decimal(sal_a))),
                (f"Salary: {b}", fmt(Decimal(sal_b))),
                ("Profit-sharing ratio", f"{a} : {b} = {ra}:{rb}"),
            ],
            form="fields", fields=[(s.key, s.label) for s in specs],
            model_answer=[(s.label, fmt(s.model)) for s in specs],
        )
        return q, specs

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def specs(self, seed: int) -> list[FieldSpec]:
        return self.build(seed)[1]

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        specs = self.specs(question.seed)
        return mark_fields(specs, {s.key: form.get(s.key, "") for s in specs})


DRILL = register(PartnershipAppropriationDrill())
