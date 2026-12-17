from decimal import Decimal as D

from ledgerdrills.engine import JournalEntry
from ledgerdrills.marking import (CORRECT, OMITTED, OWN_FIGURE, SIDE_REVERSED, TRANSPOSITION,
                                  WRONG_ACCOUNT, WRONG_AMOUNT, FieldSpec, mark_fields,
                                  mark_journal)

MODEL = [JournalEntry("1", "bank", "sales", D("1254"))]


def row(dr="bank", cr="sales", amt="1254"):
    return mark_journal(MODEL, [{"debit": dr, "credit": cr, "amount": amt}]).items[0]


def test_full_marks_row():
    r = row(amt="R1 254,00")
    assert (r.awarded, r.available, r.codes, r.key, r.label) == (3, 3, [CORRECT], "row1", "Transaction 1")
    assert r.expected == "Dr Bank / Cr Sales R1 254,00" == r.given


def test_missing_and_blank_rows():
    res = mark_journal(MODEL * 2, [{"debit": "", "credit": "", "amount": " "}])
    assert [(i.awarded, i.codes) for i in res.items] == [(0, [OMITTED]), (0, [OMITTED])]
    assert res.available == 6


def test_side_reversed():
    r = row(dr="sales", cr="bank")
    assert (r.awarded, r.codes) == (1, [SIDE_REVERSED])


def test_wrong_account_and_omitted_account():
    r = row(dr="equipment", cr="capital")
    assert (r.awarded, r.codes) == (1, [WRONG_ACCOUNT])
    r = row(cr="")
    assert (r.awarded, r.codes) == (2, [OMITTED])
    r = row(dr="mystery")
    assert r.given.startswith("Dr mystery / Cr Sales")


def test_amount_codes():
    assert row(amt="1524").codes == [TRANSPOSITION]
    assert row(amt="1300").codes == [WRONG_AMOUNT]
    assert row(amt="").codes == [OMITTED]
    assert row(amt="abc").codes == [OMITTED]


SPECS = [
    FieldSpec("gross", "Gross profit", D("400")),
    FieldSpec("net", "Net profit", D("300"), marks=2,
              compute=lambda v: (v["gross"] if v["gross"] is not None else D("400")) - 100),
]


def test_fields_correct_and_own_figure():
    res = mark_fields(SPECS, {"gross": "500", "net": "400"})
    assert [(i.awarded, i.codes) for i in res.items] == [(0, [WRONG_AMOUNT]), (2, [OWN_FIGURE])]
    res = mark_fields(SPECS, {"gross": "400", "net": "R300"})
    assert (res.awarded, res.available) == (3, 3)
    assert res.items[1].codes == [CORRECT] and res.items[1].expected == "R300,00"


def test_fields_omitted_transposition_tolerance():
    res = mark_fields(SPECS, {"net": "30"})
    assert [i.codes for i in res.items] == [[OMITTED], [WRONG_AMOUNT]]
    assert mark_fields([FieldSpec("a", "A", D("1254"))], {"a": "1425"}).items[0].codes == [TRANSPOSITION]
    tol = FieldSpec("a", "A", D("100"), tolerance=D("1"))
    assert mark_fields([tol], {"a": "100.80"}).items[0].codes == [CORRECT]


def test_field_units_shown_in_feedback():
    from decimal import Decimal
    from ledgerdrills.marking import FieldSpec, mark_fields
    specs = [FieldSpec("gp", "Gross profit on sales (%)", Decimal("28.57")),
             FieldSpec("cr", "Current ratio (x : 1)", Decimal("1.5")),
             FieldSpec("dc", "Debtors' collection period (days)", Decimal("45")),
             FieldSpec("be", "Break-even point (units)", Decimal("4122")),
             FieldSpec("tax", "Income tax (27% of net profit)", Decimal("459540")),
             FieldSpec("x", "Anything", Decimal("2"), unit="times")]
    r = mark_fields(specs, {"gp": "28,57", "cr": "1,5"})
    shown = {i.key: (i.expected, i.given) for i in r.items}
    assert shown["gp"] == ("28,57%", "28,57%")
    assert shown["cr"] == ("1,5 : 1", "1,5 : 1")
    assert shown["dc"][0] == "45 days"
    assert shown["be"][0] == "4 122 units"
    assert shown["tax"][0] == "R459 540,00"
    assert shown["x"][0] == "2 times"
    assert r.items[0].awarded == 1 and r.items[1].awarded == 1
