"""Grade 11 non-profit organisations (clubs): membership fees and the statement of
receipts and payments."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g11 import TOWNS, Choice, FieldsDrill, g11_place, rands, shuffled, val

SPORTS = ["Tennis", "Chess", "Netball", "Hiking", "Rugby", "Cycling", "Drama", "Soccer"]


class ClubReceiptsPaymentsDrill(FieldsDrill):
    id = "g11-club-receipts-payments"
    topic = "Clubs"
    title = "Club: membership fees and receipts and payments"

    def parts(self, rng):
        club = f"{rng.choice(TOWNS)} {rng.choice(SPORTS)} Club"
        fee = rng.randrange(300, 1_501, 50)
        members = rng.randrange(80, 241)
        prepaid0 = rng.randrange(3, 15)           # paid their 2026 fees during 2025
        arrears0 = rng.randrange(4, 18)           # still owed 2025 fees on 1 January 2026
        paid_now = members - prepaid0 - rng.randrange(3, 16)
        advance = rng.randrange(2, 12)            # paid 2027 fees during 2026
        entrance = rng.randrange(5, 25) * rng.choice([100, 150, 200])
        donations = rng.randrange(2_000, 15_001, 100)
        fundraising = rng.randrange(5_000, 30_001, 10)
        hall = rng.randrange(12, 36) * 1_000
        wages = rng.randrange(20_000, 60_001, 100)
        equipment = rng.randrange(5_000, 40_001, 100)
        affiliation = rng.randrange(1_500, 6_001, 100)
        refreshments = rng.randrange(3_000, 12_001, 10)
        opening = rng.randrange(8_000, 40_001, 10)

        mf_cash = (arrears0 + paid_now + advance) * fee
        receipts = mf_cash + entrance + donations + fundraising
        payments = hall + wages + equipment + affiliation + refreshments
        closing = opening + receipts - payments
        if closing < 0:
            donations += -closing + 5_000
            receipts += -closing + 5_000
            closing = 5_000
        income = members * fee
        arrears_end = (members - prepaid0 - paid_now) * fee
        advance_end = advance * fee

        def c_rec(v):
            return val(v, "mf_cash", mf_cash) + entrance + donations + fundraising

        def c_close(v):
            return opening + val(v, "receipts", receipts) - val(v, "payments", payments)

        parts = [
            FieldSpec("mf_cash", "Membership fees received in cash during 2026", Decimal(mf_cash), 2),
            FieldSpec("receipts", "Total receipts", Decimal(receipts), compute=c_rec),
            FieldSpec("payments", "Total payments", Decimal(payments)),
            FieldSpec("closing", "Bank balance on 31 December 2026", Decimal(closing), 2,
                      compute=c_close),
            FieldSpec("income", "Membership fees income for 2026 (Income and Expenditure)",
                      Decimal(income), 2),
            FieldSpec("arrears", "Membership fees in arrears on 31 December 2026",
                      Decimal(arrears_end), 2),
            FieldSpec("advance", "Membership fees received in advance on 31 December 2026",
                      Decimal(advance_end), 2),
            Choice("fund", "In a club, the partnership's Capital is replaced by the",
                   shuffled(rng, ["Accumulated fund", "Surplus", "Membership fees",
                                  "Current account"]), "Accumulated fund"),
            Choice("surplus", "When a club's income exceeds its expenditure, the result is a",
                   shuffled(rng, ["Surplus", "Deficit", "Net profit"]), "Surplus"),
        ]
        facts = [
            ("Members and annual fee", f"{members} members at {rands(fee)} each"),
            ("Bank on 1 January 2026", f"{rands(opening)} favourable"),
            ("Fees received in 2026", f"{arrears0} members paid their 2025 arrears, "
                                      f"{paid_now} paid for 2026, {advance} paid for 2027"),
            ("Paid in advance during 2025", f"{prepaid0} members had already paid for 2026"),
            ("Other receipts", f"entrance fees {rands(entrance)}; donations {rands(donations)}; "
                               f"fundraising {rands(fundraising)}"),
            ("Payments", f"hall rent {rands(hall)}; wages {rands(wages)}; equipment "
                         f"{rands(equipment)}; affiliation fees {rands(affiliation)}; "
                         f"refreshments {rands(refreshments)}"),
        ]
        notes = (f"The statement of receipts and payments is a summary of cash only: membership "
                 f"cash is ({arrears0} + {paid_now} + {advance}) x {rands(fee)} = {rands(mf_cash)}, "
                 f"whichever year it was for. The income for 2026 is every member's fee for "
                 f"2026: {members} x {rands(fee)} = {rands(income)}. Members who have not paid "
                 f"for 2026 ({members - prepaid0 - paid_now}) are in arrears (a current asset); "
                 f"2027 fees received now ({rands(advance_end)}) are a current liability. "
                 f"Bank: {rands(opening)} + {rands(receipts)} - {rands(payments)} = "
                 f"{rands(closing)}.")
        instructions = (f"The {club}'s financial year ended 31 December 2026. Calculate the "
                        "amounts below.")
        return parts, instructions, facts, notes


DRILL = register(ClubReceiptsPaymentsDrill())
g11_place(DRILL.id, 2, "Non-profit organisations (clubs): membership fees, statement of "
          "receipts and payments")
