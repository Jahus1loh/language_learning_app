import pytest

from src.lingua.config.settings import section
from src.lingua.fatigue.vision_score import vision_score

SETTINGS = section("fatigue")["vision"]
FULL_CHANGE = SETTINGS["full_change"]
WEIGHTS = SETTINGS["weights"]
BASELINE = {"ear": 0.3, "mar": 0.1, "blinks_per_minute": 15.0, "perclos": 5.0,
            "yawns_per_minute": 0.0}


def moved(**changes):
    """The baseline with some measures moved by the given amounts."""
    return {name: value + changes.get(name, 0.0) for name, value in BASELINE.items()}


def test_baseline_values_mean_no_fatigue():
    assert vision_score(moved(), BASELINE) == 0.0


def test_one_measure_counts_with_its_weight():
    score = vision_score(moved(perclos=FULL_CHANGE["perclos"]), BASELINE)
    assert score == pytest.approx(WEIGHTS["perclos"] / sum(WEIGHTS.values()))


def test_lower_eye_openness_is_tiredness():
    score = vision_score(moved(ear=FULL_CHANGE["ear"]), BASELINE)
    assert score == pytest.approx(WEIGHTS["ear"] / sum(WEIGHTS.values()))


def test_score_stops_at_one():
    far = {name: change * 3 for name, change in FULL_CHANGE.items()}
    assert vision_score(moved(**far), BASELINE) == 1.0


def test_looking_fresher_than_baseline_is_not_negative():
    assert vision_score(moved(perclos=-5.0, ear=0.1), BASELINE) == 0.0


@pytest.mark.parametrize("means, baseline", [(None, BASELINE), (BASELINE, None)])
def test_no_score_without_face_or_baseline(means, baseline):
    assert vision_score(means, baseline) is None
