import pytest

from ledgerdrills.accounts import CHART, Account, Kind, add_accounts
from ledgerdrills.curriculum import CAPS, CapsPlacement, place
from ledgerdrills.drills import DRILLS
from ledgerdrills.marking import CORRECT, OMITTED, WRONG_OPTION, mark_choices


def test_drills_are_discovered():
    assert {"g10-general-journal", "g11-partnership-appropriation", "g12-inventory-valuation"} <= set(DRILLS)


def test_add_accounts_is_idempotent_and_rejects_conflicts():
    acc = Account("test_suspense", "Suspense", Kind.ASSET)
    add_accounts(acc)
    add_accounts(acc)
    assert CHART["test_suspense"] == acc
    with pytest.raises(ValueError):
        add_accounts(Account("test_suspense", "Other", Kind.LIABILITY))
    del CHART["test_suspense"]


def test_drawings_is_debit_normal():
    assert CHART["drawings"].normal_side == "debit"
    assert CHART["capital"].normal_side == "credit"


def test_place_rejects_conflicting_placement():
    pl = CAPS["g10-general-journal"]
    assert place("g10-general-journal", pl) is pl
    with pytest.raises(ValueError):
        place("g10-general-journal", CapsPlacement(10, 2, 1, "x", ("caps-accounting-fet",)))


def test_mark_choices():
    r = mark_choices({"a": ("Concept", "Prudence", 1), "b": ("Control", "Division of duties", 2)},
                     {"a": "Prudence", "b": "Going concern"})
    assert [i.codes for i in r.items] == [[CORRECT], [WRONG_OPTION]]
    assert (r.awarded, r.available) == (1, 3)
    assert mark_choices({"a": ("x", "y", 1)}, {}).items[0].codes == [OMITTED]
