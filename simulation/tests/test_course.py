from simulation.course import (
    PREFIXES,
    answer,
    items_of,
    lesson_path,
    unit_test_path,
    units_from,
)
from src.lingua.config.config import Config
from src.lingua.content import ContentStore
from src.lingua.course.grading import check

UNITS = ContentStore(Config.CONTENT_DIR).units
LESSONS = [lesson for unit in UNITS for lesson in unit["lessons"]]
QUESTIONS = [question for unit in UNITS for question in unit["test"]["questions"]]


def form_items():
    """Every lesson item answered in a form (not flashcards), and every test question."""
    lessons = [items_of(lesson) for lesson in LESSONS if lesson["type"] != "vocabulary"]
    return [item for items in lessons for item in items] + QUESTIONS


def test_every_lesson_type_can_be_answered():
    assert {lesson["type"] for lesson in LESSONS} <= set(PREFIXES)


def test_units_start_at_the_chosen_level():
    assert units_from(UNITS, UNITS[0]["level"]) == UNITS
    assert units_from(UNITS, UNITS[-1]["level"]) == UNITS[-1:]


def test_every_unit_has_a_test():
    assert all(unit["test"] and unit["test"]["questions"] for unit in UNITS)


def test_right_answers_are_accepted_and_wrong_ones_are_not():
    for item in form_items():
        assert check(item, answer(item, True)), item["id"]
        assert not check(item, answer(item, False)), item["id"]


def test_paths_use_the_module_prefix_and_the_unit():
    deck = next(lesson for lesson in LESSONS if lesson["type"] == "vocabulary")
    assert lesson_path(deck) == f"/flashcards/{deck['id']}"
    assert unit_test_path(UNITS[0]) == f"/test/{UNITS[0]['id']}"
