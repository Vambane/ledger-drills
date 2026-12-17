from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS


def test_every_drill_has_a_caps_placement():
    assert set(DRILLS) <= set(CAPS)


def test_placement_matches_drill():
    for drill_id, drill in DRILLS.items():
        caps = CAPS[drill_id]
        assert (caps.grade, caps.paper) == (drill.grade, drill.paper)
        assert 1 <= caps.term <= 4
        assert caps.sources
