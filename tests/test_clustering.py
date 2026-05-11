from app.clustering import decayed_inheritance


def test_decayed_inheritance_reduces_score():
    assert decayed_inheritance(1.0) == 0.85
    assert decayed_inheritance(0.5) == 0.425
