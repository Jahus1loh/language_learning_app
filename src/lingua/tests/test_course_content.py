"""Sanity checks for the real course content in content/units/."""
from src.lingua.config.config import Config
from src.lingua.content import ContentStore
from src.lingua.course.grading import check
from src.lingua.course.schema import SCHEMA
from src.lingua.modules import BY_TYPE

STORE = ContentStore(Config.CONTENT_DIR)


def test_all_content_files_load():
    assert STORE.errors == []


def test_course_has_three_levels_in_order():
    assert [unit["level"] for unit in STORE.units] == ["A2", "B1", "B2"]


def test_every_unit_has_lessons_and_a_ten_question_test():
    for unit in STORE.units:
        assert len(unit["lessons"]) >= 4, unit["id"]
        assert len(unit["test"]["questions"]) == 10, unit["id"]


def test_every_lesson_type_has_a_module():
    assert all(lesson["type"] in BY_TYPE for lesson in STORE.lessons.values())


def test_gap_sentences_contain_a_gap():
    gaps = [q for unit in STORE.units for q in unit["test"]["questions"] if q["kind"] == "gap"]
    gaps += [i for lesson in STORE.all("grammar") for i in lesson["items"]]
    assert all("___" in item["sentence"] for item in gaps)


def stated_answer(item):
    if "options" in item:
        return item["answer"]
    return item.get("answer") or item.get("right") or item["answers"][0]


def graded_items():
    tests = [q for unit in STORE.units for q in unit["test"]["questions"]]
    lessons = [i for ls in STORE.lessons.values() if ls["type"] != "vocabulary"
               for i in ls[SCHEMA[ls["type"]][0]]]
    return tests + lessons


def test_every_stated_answer_is_accepted_by_the_grader():
    rejected = [item["id"] for item in graded_items() if not check(item, stated_answer(item))]
    assert rejected == []
