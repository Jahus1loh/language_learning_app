import pytest

from src.lingua.config.settings import section
from src.lingua.fatigue.behaviour_score import (
    accuracy_score,
    behaviour_score,
    idle_score,
    slowdown_score,
)

SETTINGS = section("fatigue")["behaviour"]
BASELINE_ANSWERS = SETTINGS["baseline_answers"]
RECENT_ANSWERS = SETTINGS["recent_answers"]
SAMPLES = SETTINGS["accuracy_samples"]
IDLE_GAP = SETTINGS["idle_gap_seconds"]


def answers(times_ms, activity="reading", start=0.0):
    """Item answers one second apart, with the given answer times."""
    return [{"kind": "item_answered", "activity": activity, "ms": ms, "t": start + second}
            for second, ms in enumerate(times_ms)]


def cards(known_list):
    return [{"kind": "card_answered", "known": known, "ms": 1000, "t": float(second)}
            for second, known in enumerate(known_list)]


def test_no_slowdown_score_until_baseline_and_recent_answers_exist():
    events = answers([1000] * (BASELINE_ANSWERS + RECENT_ANSWERS - 1))
    assert slowdown_score(events, SETTINGS) is None


def test_steady_pace_means_no_slowdown():
    events = answers([1000] * (BASELINE_ANSWERS + RECENT_ANSWERS))
    assert slowdown_score(events, SETTINGS) == 0.0


def test_answering_twice_as_slowly_is_full_slowdown():
    events = answers([1000] * BASELINE_ANSWERS + [2000] * RECENT_ANSWERS)
    assert slowdown_score(events, SETTINGS) == pytest.approx(1.0 / SETTINGS["full_slowdown"])


def test_switching_activity_is_not_a_slowdown():
    fast_cards = answers([1000] * BASELINE_ANSWERS, activity="vocabulary")
    slow_reading = answers([20000] * BASELINE_ANSWERS, activity="reading")
    assert slowdown_score(fast_cards + slow_reading, SETTINGS) is None


def test_fewer_known_cards_raise_accuracy_score():
    events = cards([True] * SAMPLES + [False] * SAMPLES)
    assert accuracy_score(events, SETTINGS) == 1.0


def test_lesson_scores_count_as_accuracy():
    lesson = {"kind": "lesson_completed", "score": 8, "total": 10, "t": 0.0}
    events = [lesson] * (2 * SAMPLES)
    assert accuracy_score(events, SETTINGS) == 0.0


def test_long_pauses_count_as_idle_gaps():
    events = answers([1000], start=0) + answers([1000], start=IDLE_GAP + 1)
    assert idle_score(events, now=IDLE_GAP + 1, settings=SETTINGS) == pytest.approx(
        1 / SETTINGS["full_idle_gaps"])


def test_old_pauses_are_forgotten():
    events = answers([1000], start=0) + answers([1000], start=IDLE_GAP + 1)
    later = SETTINGS["idle_window_seconds"] + IDLE_GAP + 1
    assert idle_score(events, now=later, settings=SETTINGS) == 0.0


def test_no_events_means_no_score():
    assert behaviour_score([], now=0) is None


def test_missing_sub_scores_are_left_out():
    events = answers([1000] * BASELINE_ANSWERS + [2000] * RECENT_ANSWERS)
    weights = SETTINGS["weights"]
    expected = weights["slowdown"] / (weights["slowdown"] + weights["idle"])
    assert behaviour_score(events, now=events[-1]["t"]) == pytest.approx(expected)


@pytest.mark.parametrize("bad_ms", ["abc", None, -5, True, [1]])
def test_broken_answer_times_are_skipped(bad_ms):
    events = answers([1000] * (BASELINE_ANSWERS + RECENT_ANSWERS))
    events.append({"kind": "item_answered", "activity": "reading", "ms": bad_ms, "t": 99.0})
    assert slowdown_score(events, SETTINGS) == 0.0


@pytest.mark.parametrize("bad_event", [
    {"kind": "card_answered", "ms": 1000, "t": 0.0},
    {"kind": "card_answered", "known": "yes", "ms": 1000, "t": 0.0},
    {"kind": "lesson_completed", "score": "8", "total": 10, "t": 0.0},
    {"kind": "lesson_completed", "score": 8, "total": 0, "t": 0.0},
])
def test_broken_correctness_is_skipped(bad_event):
    events = cards([True] * (2 * SAMPLES)) + [bad_event]
    assert accuracy_score(events, SETTINGS) == 0.0


def test_unhashable_activity_falls_back_to_text():
    events = answers([1000] * (BASELINE_ANSWERS + RECENT_ANSWERS), activity={"x": 1})
    assert slowdown_score(events, SETTINGS) == 0.0


def test_being_away_is_not_an_idle_gap():
    back = SETTINGS["away_seconds"] + 1
    events = answers([1000], start=0) + answers([1000], start=back)
    assert idle_score(events, now=back, settings=SETTINGS) == 0.0


@pytest.mark.parametrize("kind", ["intervention_accepted", "intervention_finished"])
def test_pauses_around_our_interventions_are_not_idle(kind):
    intervention = {"kind": kind, "t": 1.0}
    events = answers([1000], start=0) + [intervention] + answers([1000], start=IDLE_GAP + 10)
    assert idle_score(events, now=IDLE_GAP + 10, settings=SETTINGS) == 0.0


def test_weak_start_does_not_hide_a_later_drop():
    events = cards([False] * SAMPLES + [True] * (3 * SAMPLES) + [False] * (SAMPLES // 2)
                   + [True] * (SAMPLES - SAMPLES // 2))
    earlier = (3 * SAMPLES) / (4 * SAMPLES)
    recent = (SAMPLES - SAMPLES // 2) / SAMPLES
    expected = min((earlier - recent) / SETTINGS["full_accuracy_drop"], 1.0)
    assert accuracy_score(events, SETTINGS) == pytest.approx(expected)


def test_baseline_is_every_sample_before_the_last_ones():
    events = cards([True] * (2 * SAMPLES) + [False] * SAMPLES + [True] * SAMPLES)
    assert accuracy_score(events, SETTINGS) == 0.0


def test_slow_start_does_not_hide_a_later_slowdown():
    events = answers([3000] * BASELINE_ANSWERS + [1000] * (2 * BASELINE_ANSWERS)
                     + [2000] * RECENT_ANSWERS)
    assert slowdown_score(events, SETTINGS) == pytest.approx(1.0 / SETTINGS["full_slowdown"])


def paused_answers(count, start=0.0):
    """count answers, each after a pause that counts as idle (not long enough to be away)."""
    return [{"kind": "item_answered", "activity": "reading", "ms": 1000,
             "t": start + index * (IDLE_GAP + 1)} for index in range(count)]


def test_pauses_alone_count_at_most_as_medium():
    events = paused_answers(SETTINGS["full_idle_gaps"] + 1)
    assert idle_score(events, now=events[-1]["t"], settings=SETTINGS) == 1.0
    assert behaviour_score(events, now=events[-1]["t"]) == SETTINGS["idle_only_cap"]


def test_pauses_are_not_capped_once_answers_can_be_compared():
    steady = answers([1000] * (BASELINE_ANSWERS + RECENT_ANSWERS))
    events = steady + paused_answers(SETTINGS["full_idle_gaps"] + 1, start=steady[-1]["t"] + 1)
    weights = SETTINGS["weights"]
    full_idle = weights["idle"] / (weights["slowdown"] + weights["idle"])  # idle at 1.0, not capped
    assert behaviour_score(events, now=events[-1]["t"]) == pytest.approx(full_idle)
