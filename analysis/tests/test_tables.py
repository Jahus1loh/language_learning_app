import pandas as pd

from analysis import tables
from analysis.load import StudyData

SETTINGS = {"camera": {"min_face_coverage": 0.5, "min_fps": 15, "calibration_seconds": 60,
                       "compare_seconds": 120}, "figures": {"last_seconds": 120}}


def study(survey=None):
    """One session without camera data (like the simulation)."""
    events = pd.DataFrame([
        {"participant": "A-8", "session_id": "s1", "t": 0.0, "kind": "session_started"},
        {"participant": "A-8", "session_id": "s1", "t": 30.0, "kind": "item_answered"}])
    participants = pd.DataFrame({"participant": ["A-8"], "code": ["P01A"], "level": ["A2"]})
    return StudyData({"events": events, "participants": participants,
                      "vision_metrics": pd.DataFrame(), "camera_sessions": pd.DataFrame()}, survey)


def test_tables_without_questionnaire_or_camera():
    rows = tables.session_rows(study(), SETTINGS)
    assert tables.tab1(rows)[["code", "session", "answers"]].values.tolist() == [["P01A", 1, 1]]
    assert tables.tab2(rows)["median_fps"].isna().all()
    assert tables.tab3(rows)["blinks_detected"].isna().all()


def test_questionnaire_answers_reach_tab1_and_the_blink_check():
    survey = pd.DataFrame({"participant": ["P01A"], "session": [1], "kss_pre": [3],
                           "blinks_counted": [14], "vision": [2]})
    rows = tables.session_rows(study(survey), SETTINGS)
    assert tables.tab1(rows)["kss_pre"].tolist() == [3]
    assert tables.tab3(rows)["blinks_counted"].tolist() == [14]
    assert tables.tab2(rows)["glasses"].tolist() == ["tak"]


def test_tests_table_has_a_row_per_test_even_without_data():
    rows = tables.session_rows(study(), SETTINGS)
    assert len(tables.tab4(rows, study(), SETTINGS)) == 6
