"""What each session's events say: answers, % correct, interventions, fatigue score."""
import pandas as pd

from analysis.frames import with_columns

ANSWER_KINDS = ["item_answered", "card_answered"]
SCORED_KINDS = ["lesson_completed", "test_submitted"]
TLX = ["tlx_mental", "tlx_physical", "tlx_temporal", "tlx_performance", "tlx_effort",
       "tlx_frustration"]


def of_kinds(events, kinds):
    return events[events["kind"].isin(kinds)]


def answers(events):
    return of_kinds(events, ANSWER_KINDS).groupby("session_id").size().rename("answers")


def percent_correct(events):
    """Σ score / Σ total over finished lessons (flashcards: known first time) and tests."""
    sums = of_kinds(events, SCORED_KINDS).groupby("session_id")[["score", "total"]].sum()
    return (100 * sums["score"] / sums["total"]).rename("percent_correct")


def interventions(events):
    counts = {f"interventions_{action}": of_kinds(events, [f"intervention_{action}"])
              .groupby("session_id").size() for action in ("shown", "accepted")}
    return pd.DataFrame(counts)


def mean_fatigue(events):
    samples = of_kinds(events, ["fatigue_sample"])
    return samples.groupby("session_id")["score"].mean().rename("mean_fatigue")


def last_fatigue(events, seconds):
    """Mean fatigue score over each session's last `seconds` of samples (Rys. 4)."""
    samples = of_kinds(events, ["fatigue_sample"])
    end = samples.groupby("session_id")["t"].transform("max")
    recent = samples[samples["t"] >= end - seconds]
    return recent.groupby("session_id")["score"].mean().rename("last_fatigue")


def session_measures(events, last_seconds):
    events = with_columns(events, ["score", "total"])
    parts = [answers(events), percent_correct(events), interventions(events),
             mean_fatigue(events), last_fatigue(events, last_seconds)]
    return pd.concat(parts, axis=1)


def with_rtlx(table):
    """Raw NASA-TLX: the mean of the six dimensions (when the questionnaire is there)."""
    return table.assign(rtlx=table[TLX].mean(axis=1)) if set(TLX) <= set(table.columns) else table
