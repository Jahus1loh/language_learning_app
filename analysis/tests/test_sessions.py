import pandas as pd

from analysis import sessions

EVENTS = pd.DataFrame({"participant": ["A-8", "A-8", "A-8", "A-9", "A-8"],
                       "session_id": ["s1", "s1", "s2", "s3", "s2"],
                       "t": [100.0, 580.0, 5000.0, 200.0, 5480.0]})
PARTICIPANTS = pd.DataFrame({"participant": ["A-8", "A-9"], "code": ["P01A", "P02A"],
                             "level": ["A2", "B1"]})


def table():
    return sessions.session_table(EVENTS, PARTICIPANTS).set_index("session_id")


def test_sessions_are_numbered_per_person_in_start_order():
    assert table()["session"].to_dict() == {"s1": 1, "s2": 2, "s3": 1}


def test_length_code_level_and_device_of_a_session():
    row = table().loc["s1"]
    assert (row["seconds"], row["code"], row["level"], row["device"]) == (480.0, "P01A", "A2", "A")


def test_questionnaire_rows_match_on_code_and_session_number():
    survey = pd.DataFrame({"participant": ["P01A", "P01A", "P02A"], "session": [1, 2, None],
                           "kss_pre": [3, 7, 5]})
    matched = sessions.with_survey(sessions.session_table(EVENTS, PARTICIPANTS), survey)
    assert matched.set_index("session_id")["kss_pre"].to_dict() == {"s1": 3, "s2": 7, "s3": 5}


def test_an_older_questionnaire_without_session_numbers_means_first_sessions():
    survey = pd.DataFrame({"participant": ["P02A"], "kss_pre": [5]})
    matched = sessions.with_survey(sessions.session_table(EVENTS, PARTICIPANTS), survey)
    assert matched.set_index("session_id")["kss_pre"].dropna().to_dict() == {"s3": 5}


def test_device_names_can_be_longer_than_one_letter():
    assert sessions.device_of(pd.Series(["SIM-2", "A-10"])).tolist() == ["SIM", "A"]
