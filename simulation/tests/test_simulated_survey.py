import csv

import pytest

from simulation import survey
from simulation.settings import section

LEARNERS, SURVEY = section("learners"), section("survey")
MAY_BE_EMPTY = {"int_helped", "int_disturbed",  # empty when no break appeared
                "blinks_counted"}  # nobody counts blinks: the simulation has no camera


def rows():
    return [survey.survey_row(learner, SURVEY) for learner in LEARNERS]


def test_every_answer_is_a_template_column():
    for row in rows():
        assert set(row) <= set(survey.columns())


def test_rows_are_labelled_and_the_pre_kss_is_the_login_rating():
    for learner, row in zip(LEARNERS, rows()):
        assert row["comments"] == SURVEY["label"] and "SIMULATED" in row["comments"]
        assert row["kss_pre"] == learner["kss"]


def test_only_break_questions_and_the_blink_count_may_be_left_empty():
    for row in rows():
        assert set(survey.columns()) - set(row) <= MAY_BE_EMPTY


def test_file_has_the_template_header_and_one_row_per_learner(tmp_path):
    path = tmp_path / "sim" / "survey.csv"
    survey.write_survey(path, LEARNERS, SURVEY)
    with path.open(encoding="utf-8", newline="") as written:
        reader = csv.DictReader(written)
        assert reader.fieldnames == survey.columns()
        assert [row["participant"] for row in reader] == [learner["code"] for learner in LEARNERS]


def test_an_answer_that_is_not_a_column_is_refused(tmp_path):
    learner = {**LEARNERS[0], "survey": {"kss_postt": 3}}
    with pytest.raises(ValueError):
        survey.write_survey(tmp_path / "survey.csv", [learner], SURVEY)


def test_analysis_paths_stay_in_the_simulation_folder():
    folder = section("environment")["data_dir"]
    assert all(path.startswith(folder + "/") for path in section("analysis")["paths"].values())
