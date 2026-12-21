import pandas as pd

from analysis import figure_data


def event(kind, t, session="s1", **data):
    return {"kind": kind, "t": t, "t_rel": t, "session_id": session, **data}


def test_inactive_period_runs_from_the_last_activity_to_the_return():
    events = pd.DataFrame([event("inactivity_ended", 300.0, seconds=120)])
    assert figure_data.inactive_periods(events) == [(3.0, 5.0)]


def test_each_intervention_gets_one_outcome():
    events = pd.DataFrame([
        event("intervention_shown", 10, type="micro_exercise"),
        event("intervention_accepted", 11, type="micro_exercise"),
        event("intervention_finished", 50, type="micro_exercise"),
        event("intervention_shown", 200, type="break_menu"),
        event("intervention_dismissed", 203, type="break_menu"),
        event("intervention_shown", 400, type="micro_exercise")])
    outcomes = figure_data.intervention_outcomes(events)
    assert outcomes["outcome"].tolist() == ["dokończone", "odrzucone", "bez zakończenia"]
    assert figure_data.outcome_counts(outcomes).loc["micro_exercise"].tolist() == [1, 0, 1]


def test_median_over_sessions_on_normalised_time():
    rows = pd.DataFrame({"session_id": ["a", "a", "b", "b"], "t_rel": [25.0, 100.0, 50.0, 200.0],
                         "score": [0.2, 0.4, 0.6, 0.8]})
    median = figure_data.median_line(figure_data.normalised(rows), bins=2)
    assert median.round(2).tolist() == [0.4, 0.6]


def test_labels_are_moved_apart_but_keep_their_order():
    assert figure_data.spread([0.5, 0.52, 0.1], 0.06) == [0.5, 0.56, 0.1]
