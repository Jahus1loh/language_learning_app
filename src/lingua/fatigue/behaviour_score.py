"""Behavioural fatigue score from this session's events: slower answers, fewer
correct ones and long idle gaps, combined into one number from 0 (fresh) to 1 (tired).
Events are the dicts written by events.record()."""
from itertools import pairwise
from statistics import mean, median

from src.lingua.config.settings import section
from src.lingua.fatigue.scoring import clamp, weighted_mean

ANSWER_KINDS = ("card_answered", "item_answered")


def behaviour_settings():
    return section("fatigue")["behaviour"]


def is_number(value):
    """True for int and float, but not for bool (which Python counts as an int)."""
    return isinstance(value, int | float) and not isinstance(value, bool)


def is_valid_answer(event):
    """Answers come from the browser, so a missing or broken time is skipped."""
    return event["kind"] in ANSWER_KINDS and is_number(event.get("ms")) and event["ms"] >= 0


def activity(event):
    """The lesson type sent by the page, else the event kind (e.g. card_answered)."""
    return str(event.get("activity") or event["kind"])


def answer_times(events):
    """{activity: [ms, ...]} in answer order."""
    times = {}
    for event in filter(is_valid_answer, events):
        times.setdefault(activity(event), []).append(event["ms"])
    return times


def activity_slowdown(times, settings):
    """How much slower the last recent_answers are than all earlier answers of the activity
    (0.5 = +50%), so a slow start does not hide a later slowdown. None until there are
    baseline_answers earlier ones."""
    earlier_needed, last = settings["baseline_answers"], settings["recent_answers"]
    if len(times) < earlier_needed + last:
        return None
    return median(times[-last:]) / max(median(times[:-last]), 1) - 1


def slowdown_score(events, settings):
    slowdowns = [activity_slowdown(times, settings) for times in answer_times(events).values()]
    known = [slowdown for slowdown in slowdowns if slowdown is not None]
    return clamp(mean(known) / settings["full_slowdown"]) if known else None


def card_correctness(event):
    known = event.get("known")
    return float(known) if isinstance(known, bool) else None


def score_ratio(event):
    score, total = event.get("score"), event.get("total")
    if is_number(score) and is_number(total) and total > 0:
        return score / total
    return None


def correctness(event):
    """1/0 for a flashcard, score/total for a finished lesson or test, else None."""
    if event["kind"] == "card_answered":
        return card_correctness(event)
    return score_ratio(event)


def accuracy_score(events, settings):
    """The last accuracy_samples compared with all earlier ones, so a weak start
    does not hide a later drop. None until there are as many earlier samples."""
    samples = [sample for sample in map(correctness, events) if sample is not None]
    size = settings["accuracy_samples"]
    if len(samples) < 2 * size:
        return None
    drop = mean(samples[:-size]) - mean(samples[-size:])
    return clamp(drop / settings["full_accuracy_drop"])


def is_intervention(event):
    return event["kind"].startswith("intervention_")


def is_idle_pause(earlier, later, settings):
    """A pause from idle_gap_seconds up to away_seconds that none of our interventions caused."""
    if is_intervention(earlier) or is_intervention(later):
        return False
    pause = later["t"] - earlier["t"]
    return settings["idle_gap_seconds"] < pause <= settings["away_seconds"]


def idle_gaps(events, now, settings):
    """Idle pauses between the events of the last idle_window_seconds."""
    since = now - settings["idle_window_seconds"]
    recent = [event for event in events if event["t"] >= since]
    return sum(is_idle_pause(earlier, later, settings) for earlier, later in pairwise(recent))


def idle_score(events, now, settings):
    return clamp(idle_gaps(events, now, settings) / settings["full_idle_gaps"])


def capped_when_alone(scores, settings):
    """Pauses alone (no answers to compare yet) count at most idle_only_cap."""
    if scores["slowdown"] is None and scores["accuracy"] is None and scores["idle"] is not None:
        return {**scores, "idle": min(scores["idle"], settings["idle_only_cap"])}
    return scores


def behaviour_score(events, now):
    """0-1 fatigue from this session's events, or None before the first event."""
    if not events:
        return None
    settings = behaviour_settings()
    scores = {"slowdown": slowdown_score(events, settings),
              "accuracy": accuracy_score(events, settings),
              "idle": idle_score(events, now, settings)}
    return weighted_mean(capped_when_alone(scores, settings), settings["weights"])
