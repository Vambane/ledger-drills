"""Grade 11 partnerships: capital and current accounts and partners' equity."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g11 import FIRST_NAMES, Choice, FieldsDrill, g11_place, rands, shuffled, val


def side(amount) -> str:
    return f"{rands(abs(amount))} {'credit' if amount >= 0 else 'debit'}"


class PartnershipCurrentAccountsDrill(FieldsDrill):
    id = "g11-partnership-current-accounts"
    topic = "Partnerships"
    title = "Partnership: capital and current accounts"

    def parts(self, rng):
        a, b = rng.sample(FIRST_NAMES, 2)
        cap_a, cap_b = (rng.randrange(200_000, 700_001, 10_000) for _ in range(2))
        extra_a = rng.randrange(20_000, 100_001, 5_000)
        withdraw_b = rng.randrange(10_000, 60_001, 5_000)
        open_a = rng.randrange(5_000, 40_001, 100)
        open_b = rng.randrange(-30_000, 30_001, 100) or 1_000
        sal_a, sal_b = (rng.randrange(150_000, 330_001, 6_000) for _ in range(2))
        int_a, int_b = (rng.randrange(18_000, 70_001, 100) for _ in range(2))
        bonus_b = rng.choice([0, 0, 10_000, 15_000, 20_000])
        sign = -1 if rng.random() < 0.2 else 1      # a loss is shared by both partners
        share_a, share_b = (sign * rng.randrange(5_000, 120_001, 100) for _ in range(2))
        draw_a = rng.randrange(180_000, 400_001, 500)
        draw_b = sal_b + int_b + bonus_b + share_b + open_b + rng.randrange(-60_000, 40_001, 500)
        draw_b = max(draw_b, 60_000)

        cap_a_end = cap_a + extra_a
        cap_b_end = cap_b - withdraw_b
        cur_a = open_a + sal_a + int_a + share_a - draw_a
        cur_b = open_b + sal_b + int_b + bonus_b + share_b - draw_b
        equity = cap_a_end + cap_b_end + cur_a + cur_b

        def c_eq(v):
            return (val(v, "cap_a", cap_a_end) + val(v, "cap_b", cap_b_end)
                    + val(v, "cur_a", cur_a) + val(v, "cur_b", cur_b))

        nature = "Credit" if cur_b >= 0 else "Debit"
        parts = [
            FieldSpec("cap_a", f"Capital: {a}, 28 February 2027", Decimal(cap_a_end)),
            FieldSpec("cap_b", f"Capital: {b}, 28 February 2027", Decimal(cap_b_end)),
            FieldSpec("cur_a", f"Current account: {a}, closing balance", Decimal(cur_a), marks=3),
            FieldSpec("cur_b", f"Current account: {b}, closing balance", Decimal(cur_b), marks=3),
            Choice("nature", f"Nature of the closing balance of {b}'s current account",
                   shuffled(rng, ["Debit", "Credit"]), nature),
            FieldSpec("equity", "Total partners' equity on the Balance Sheet", Decimal(equity),
                      marks=2, compute=c_eq),
            Choice("salary_dr", "Partners' salaries are debited to the",
                   shuffled(rng, ["Appropriation account", "Salaries and wages account",
                                  "Capital account", "Drawings account"]),
                   "Appropriation account"),
        ]
        profit_word = "Share of profit" if share_a >= 0 else "Share of loss"
        facts = [
            ("Capital on 1 March 2026", f"{a}: {rands(cap_a)}; {b}: {rands(cap_b)}"),
            ("Capital changes", f"{a} contributed {rands(extra_a)} more; {b} withdrew "
                                f"{rands(withdraw_b)} of capital"),
            ("Current accounts on 1 March 2026", f"{a}: {side(open_a)}; {b}: {side(open_b)}"),
            ("Salaries", f"{a}: {rands(sal_a)}; {b}: {rands(sal_b)}"),
            ("Interest on capital", f"{a}: {rands(int_a)}; {b}: {rands(int_b)}"),
            ("Bonus", f"{b}: {rands(bonus_b)}" if bonus_b else "None this year"),
            (profit_word, f"{a}: {rands(abs(share_a))}; {b}: {rands(abs(share_b))}"),
            ("Drawings", f"{a}: {rands(draw_a)}; {b}: {rands(draw_b)}"),
        ]
        notes = (f"Capital accounts change only for contributions and withdrawals of capital. "
                 f"A current account is credited with salary, interest on capital, any bonus and "
                 f"a share of profit, and debited with drawings and any share of loss. {a}: "
                 f"{rands(open_a)} + {rands(sal_a)} + {rands(int_a)} {'+' if share_a >= 0 else '-'} "
                 f"{rands(abs(share_a))} - {rands(draw_a)} = {side(cur_a)}. {b} closes at "
                 f"{side(cur_b)}. Partners' equity adds both capital and both current accounts "
                 f"(a debit current balance is subtracted): {rands(equity)}.")
        instructions = (f"{a} and {b} are partners; the year ended 28 February 2027. Calculate "
                        "the balances below. Enter a debit balance on a current account as a "
                        "negative amount, for example -12500.")
        return parts, instructions, facts, notes


DRILL = register(PartnershipCurrentAccountsDrill())
g11_place(DRILL.id, 1, "Financial accounting of partnerships: capital and current accounts")
