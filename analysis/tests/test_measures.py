import pandas as pd
import pytest

from analysis import measures


def event(kind, session="s1", t=0.0, **data):
    return {"kind": kind, "session_id": session, "t": t, **data}


EVENTS = pd.DataFrame([
    event("item_answered"), event("card_answered"), event("item_answered", "s2"),
    event("lesson_completed", score=4, total=5), event("test_submitted", score=8, total=10),
    event("intervention_shown"), event("intervention_accepted"), event("intervention_shown", "s2"),
    event("fatigue_sample", t=0.0, score=0.1), event("fatigue_sample", t=300.0, score=0.5),
    event("fatigue_sample", t=400.0, score=0.7)])


def test_answers_percent_correct_and_interventions_per_session():
    table = measures.session_measures(EVENTS, last_seconds=120)
    assert table.loc["s1", "answers"] == 2 and table.loc["s2", "answers"] == 1
    assert table.loc["s1", "percent_correct"] == pytest.approx(80.0)
    assert table.loc["s2", "interventions_shown"] == 1
    assert pd.isna(table.loc["s2", "interventions_accepted"])


def test_mean_and_last_minutes_of_the_fatigue_score():
    table = measures.session_measures(EVENTS, last_seconds=120)
    assert table.loc["s1", "mean_fatigue"] == pytest.approx(13 / 30)
    assert table.loc["s1", "last_fatigue"] == pytest.approx(0.6)


def test_sessions_without_lessons_or_tests_still_work():
    table = measures.session_measures(pd.DataFrame([event("item_answered")]), last_seconds=120)
    assert table.loc["s1", "answers"] == 1


def test_rtlx_is_the_mean_of_the_six_dimensions():
    row = pd.DataFrame([dict(zip(measures.TLX, [2, 4, 6, 8, 10, 12]))])
    assert measures.with_rtlx(row)["rtlx"][0] == 7


def test_no_rtlx_without_the_questionnaire():
    assert "rtlx" not in measures.with_rtlx(pd.DataFrame({"kss_pre": [3]}))
