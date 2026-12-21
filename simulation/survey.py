"""Writes the simulated questionnaire answers to survey.csv, every row labelled as simulated."""
import csv

from simulation.settings import PROJECT_ROOT

TEMPLATE = PROJECT_ROOT / "analysis" / "survey_template.csv"


def columns():
    with TEMPLATE.open(encoding="utf-8", newline="") as template:
        return next(csv.reader(template))


def survey_row(learner, survey):
    """Shared answers, then the learner's own, then the values that follow from the learner."""
    derived = {"participant": learner["code"], "kss_pre": learner["kss"],
               "cefr": survey["cefr_codes"][learner["level"]], "comments": survey["label"]}
    return {**survey["common"], **learner["survey"], **derived}


def write_survey(path, learners, survey):
    """Columns in the template's order; an answer that is not a column raises ValueError."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as survey_file:
        writer = csv.DictWriter(survey_file, fieldnames=columns(), restval="")
        writer.writeheader()
        writer.writerows(survey_row(learner, survey) for learner in learners)
