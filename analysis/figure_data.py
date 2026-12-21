"""Data behind the figures: fatigue samples, breaks and inactive periods of a session,
every session on normalised time with the median, and the outcome of each intervention."""
import math

import pandas as pd

OUTCOMES = ["dokończone", "odrzucone", "bez zakończenia"]


def samples(events):
    """fatigue_sample rows with `minutes` since the session start."""
    rows = events[events["kind"] == "fatigue_sample"]
    return rows.assign(minutes=rows["t_rel"] / 60)


def shown(events):
    rows = events[events["kind"] == "intervention_shown"]
    return rows.assign(minutes=rows["t_rel"] / 60)


def inactive_periods(events):
    """(start, end) in minutes of each inactive period: its end and how long it lasted."""
    ended = events[events["kind"] == "inactivity_ended"]
    return list(zip((ended["t_rel"] - ended["seconds"]) / 60, ended["t_rel"] / 60))


def normalised(rows):
    """Each session's samples with `progress` = share of that session's time (0–1)."""
    span = rows.groupby("session_id")["t_rel"].transform("max")
    return rows.assign(progress=rows["t_rel"] / span)


def median_line(rows, bins):
    """Median over sessions of each session's mean score per bin of normalised time."""
    binned = rows.assign(bin=(rows["progress"] * bins).clip(upper=bins - 1).astype(int))
    median = binned.groupby(["session_id", "bin"])["score"].mean().groupby("bin").median()
    return pd.Series(median.to_numpy(), index=(median.index + 0.5) / bins)


def outcome_of(kinds):
    if "intervention_finished" in kinds:
        return OUTCOMES[0]
    return OUTCOMES[1] if "intervention_dismissed" in kinds else OUTCOMES[2]


def intervention_outcomes(events):
    """One row per intervention shown: its type and what happened to it (OUTCOMES)."""
    rows = events[events["kind"].str.startswith("intervention_")].sort_values("t", kind="stable")
    number = rows.groupby("session_id")["kind"].transform(lambda kinds: (kinds == "intervention_shown").cumsum())
    grouped = rows.assign(number=number).groupby(["session_id", "number"])
    table = grouped.agg(type=("type", "first"), kinds=("kind", set))
    return table.assign(outcome=table["kinds"].map(outcome_of))


def outcome_counts(outcomes):
    """Interventions per type (rows) and outcome (columns, in OUTCOMES order)."""
    return pd.crosstab(outcomes["type"], outcomes["outcome"]).reindex(columns=OUTCOMES, fill_value=0)


def spread(values, gap):
    """The values in the same order, moved up where needed to be at least `gap` apart."""
    placed, floor = {}, -math.inf
    for index in sorted(range(len(values)), key=values.__getitem__):
        placed[index] = floor = max(values[index], floor + gap)
    return [placed[index] for index in range(len(values))]
