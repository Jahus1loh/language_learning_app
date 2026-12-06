import pytest

from src.lingua.config.settings import section
from src.lingua.fatigue.interventions import (
    WELCOME_BACK,
    InterventionHistory,
    next_intervention,
    was_away,
)

SETTINGS = section("fatigue")["interventions"]
BY_LEVEL = SETTINGS["by_level"]
COOLDOWN = SETTINGS["cooldown_seconds"]
AWAY = section("fatigue")["behaviour"]["away_seconds"]


def after_showing(level, at=0):
    history = InterventionHistory()
    history.record_shown(BY_LEVEL[level], level, now=at)
    return history


@pytest.mark.parametrize("level", ["medium", "high"])
def test_each_tired_level_has_its_intervention(level):
    assert next_intervention(level, InterventionHistory(), [], now=0) == BY_LEVEL[level]


@pytest.mark.parametrize("level", ["low", None])
def test_no_intervention_when_not_tired(level):
    assert next_intervention(level, InterventionHistory(), [], now=0) is None


def test_cooldown_blocks_the_same_level():
    assert next_intervention("medium", after_showing("medium"), [], now=COOLDOWN - 1) is None


def test_intervention_returns_after_the_cooldown():
    assert next_intervention("medium", after_showing("medium"), [], now=COOLDOWN) == BY_LEVEL["medium"]


def test_higher_level_breaks_the_cooldown():
    assert next_intervention("high", after_showing("medium"), [], now=1) == BY_LEVEL["high"]


def test_lower_level_waits_for_the_cooldown():
    assert next_intervention("medium", after_showing("high"), [], now=1) is None


def event(kind, t):
    return {"kind": kind, "t": t}


def test_welcome_back_comes_first_after_being_away():
    events = [event("item_answered", 0)]
    assert next_intervention("high", InterventionHistory(), events, now=AWAY) == WELCOME_BACK


def test_welcome_back_ignores_the_cooldown():
    events = [event("item_answered", 0)]
    assert next_intervention("high", after_showing("high"), events, now=AWAY) == WELCOME_BACK


def test_closing_the_card_ends_the_absence():
    events = [event("item_answered", 0), event("intervention_dismissed", AWAY)]
    assert next_intervention("low", InterventionHistory(), events, now=AWAY + 1) is None


def test_away_after_a_long_pause_since_the_last_answer():
    assert was_away([event("item_answered", 0)], now=AWAY)
    assert not was_away([event("item_answered", 0)], now=AWAY - 1)


def test_not_away_before_the_first_answer():
    assert not was_away([], now=AWAY * 10)


def test_returning_from_our_break_is_not_an_absence():
    events = [event("item_answered", 0), event("intervention_finished", AWAY)]
    assert not was_away(events, now=AWAY + 10)


def test_an_intervention_being_shown_is_not_presence():
    events = [event("item_answered", 0), event("intervention_shown", 10)]
    assert was_away(events, now=AWAY)
