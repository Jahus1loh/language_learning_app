"""The paper questionnaires, the survey CSV template and its codebook must stay in step."""
import re

from analysis.settings import project_path

CODEBOOK = project_path("docs/survey_codebook.md")
TEMPLATE = project_path("analysis/survey_template.csv")
CODEBOOK_COLUMN = re.compile(r"^\| `(\w+)` \|", re.MULTILINE)
QUESTION_NUMBER = re.compile(r"^\*\*(\d+)\.", re.MULTILINE)


def codebook_columns():
    return CODEBOOK_COLUMN.findall(CODEBOOK.read_text(encoding="utf-8"))


def template_columns():
    return TEMPLATE.read_text(encoding="utf-8").strip().split(",")


def question_numbers(file_name):
    text = project_path(f"docs/{file_name}").read_text(encoding="utf-8")
    return [int(number) for number in QUESTION_NUMBER.findall(text)]


def test_codebook_describes_every_template_column_in_order():
    assert codebook_columns() == template_columns()


def test_polish_and_english_sheets_ask_the_same_numbered_questions():
    polish = question_numbers("questionnaire.md")
    assert polish == question_numbers("questionnaire_en.md")
    assert polish == list(range(1, len(polish) + 1))
