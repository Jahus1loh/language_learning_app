import pytest

from src.lingua.config.settings import section
from src.lingua.fatigue.assessment import LevelHold, fused_score, level_of

WEIGHTS = section("fatigue")["fusion"]["weights"]
LIMITS = section("fatigue")["levels"]


def test_fusion_weights_camera_and_behaviour():
    expected = WEIGHTS["camera"] / (WEIGHTS["camera"] + WEIGHTS["behaviour"])
    assert fused_score(1.0, 0.0) == pytest.approx(expected)


@pytest.mark.parametrize("camera, behaviour, expected", [
    (0.7, None, 0.7), (None, 0.4, 0.4), (None, None, None)])
def test_missing_source_leaves_the_other_alone(camera, behaviour, expected):
    assert fused_score(camera, behaviour) == pytest.approx(expected)


@pytest.mark.parametrize("score, level", [
    (0.0, "low"), (LIMITS["medium"] - 0.01, "low"), (LIMITS["medium"], "medium"),
    (LIMITS["high"] - 0.01, "medium"), (LIMITS["high"], "high"), (None, None)])
def test_score_maps_to_level(score, level):
    assert level_of(score) == level


HOLD = 60  # the hold tests set their own time; conf.toml may use 0 (no hold)


def held(seconds=HOLD):
    hold = LevelHold()
    hold.hold_seconds = seconds
    return hold


def checks(hold, timeline):
    """The shown level after each (seconds, level) check."""
    return [hold.check(level, now) for now, level in timeline]


def test_first_level_is_shown_at_once():
    assert LevelHold().check("medium", now=0) == "medium"


def test_new_level_waits_for_the_hold_time():
    shown = checks(held(), [(0, "low"), (10, "high"), (10 + HOLD - 1, "high"),
                                 (10 + HOLD, "high")])
    assert shown == ["low", "low", "low", "high"]


def test_level_that_comes_and_goes_is_never_shown():
    timeline = [(second, "high" if second % 20 else "low") for second in range(0, 4 * HOLD, 10)]
    assert set(checks(held(), timeline)) == {"low"}


def test_going_back_restarts_the_hold():
    shown = checks(held(), [(0, "low"), (1, "high"), (HOLD, "low"), (HOLD + 1, "high"),
                                 (HOLD + 2, "high")])
    assert shown[-1] == "low"


def test_zero_hold_follows_every_change():
    shown = checks(held(0), [(0, "low"), (1, "high"), (2, "medium")])
    assert shown == ["low", "high", "medium"]
