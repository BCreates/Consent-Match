import pytest
from consent_match import Match, Step, Stopped


def both(m, yes=True):
    m.answer("Ana", yes); return m.answer("Ben", yes)


def test_full_happy_path():
    m = Match("Ana", "Ben")
    assert both(m) == Step.REVIEW
    m.set_summary("Ana", "A"); m.set_summary("Ben", "B")
    assert both(m) == Step.SHARE
    assert both(m) == Step.IDEAS
    assert m.shared_view("Ana") == "B"
    assert both(m) == Step.DONE
    m.set_ideas("referral split")
    assert m.ideas == "referral split"


def test_one_no_stops_and_deletes():
    m = Match("Ana", "Ben")
    both(m); m.set_summary("Ana", "A")
    m.answer("Ana", True)
    assert m.answer("Ben", False) == Step.STOPPED
    assert m.summaries == {} and m.ideas is None
    with pytest.raises(Stopped):
        m.answer("Ana", True)


def test_no_check_without_both_yes():
    m = Match("Ana", "Ben"); m.answer("Ana", True)
    with pytest.raises(Stopped):
        m.set_summary("Ana", "A")


def test_nothing_shared_before_share_yes():
    m = Match("Ana", "Ben"); both(m); m.set_summary("Ana", "A"); m.set_summary("Ben", "B"); both(m)
    with pytest.raises(Stopped):
        m.shared_view("Ben")


def test_one_yes_waits_for_other():
    m = Match("Ana", "Ben")
    assert m.answer("Ana", True) == Step.CHECK
    assert "Ben" in m.question_for("Ana") or "public" in m.question_for("Ana")


def test_stranger_rejected():
    m = Match("Ana", "Ben")
    with pytest.raises(ValueError):
        m.answer("Cy", True)
