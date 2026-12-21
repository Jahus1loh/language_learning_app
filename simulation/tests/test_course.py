from simulation.course import PREFIXES, answer, items_of, lesson_path, lessons_from
from src.lingua.config.config import Config
from src.lingua.content import ContentStore
from src.lingua.course.grading import check

UNITS = ContentStore(Config.CONTENT_DIR).units
LESSONS = lessons_from(UNITS, UNITS[0]["level"])


def test_only_lessons_the_script_can_answer():
    assert LESSONS and all(lesson["type"] in PREFIXES for lesson in LESSONS)


def test_lessons_start_at_the_chosen_level():
    later = lessons_from(UNITS, UNITS[-1]["level"])
    assert {lesson["unit"] for lesson in later} == {UNITS[-1]["id"]}


def test_right_answers_are_accepted_and_wrong_ones_are_not():
    for lesson in LESSONS:
        for item in items_of(lesson) if lesson["type"] != "vocabulary" else []:
            assert check(item, answer(item, True)), item["id"]
            assert not check(item, answer(item, False)), item["id"]


def test_lesson_path_uses_the_module_prefix():
    deck = next(lesson for lesson in LESSONS if lesson["type"] == "vocabulary")
    assert lesson_path(deck) == f"/flashcards/{deck['id']}"
