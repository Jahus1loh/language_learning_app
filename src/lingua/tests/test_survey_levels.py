from src.lingua.course.unlocking import course_levels
from src.lingua.survey.levels import NOT_SURE, level_options, read_answer

UNITS = [{"level": "A2", "title": "Food"}, {"level": "B1", "title": "Travel"},
         {"level": "B1", "title": "Hotels"}]


def test_levels_come_once_in_course_order():
    assert course_levels(UNITS) == ["A2", "B1"]


def test_options_name_the_level_and_its_topics():
    assert level_options(UNITS)[1] == {"level": "B1", "name": "Intermediate",
                                       "topics": "Travel, Hotels"}


def test_answer_must_be_a_course_level():
    assert read_answer(UNITS, "B1") == ("B1", False)
    assert read_answer(UNITS, "C2") is None


def test_not_sure_starts_at_the_first_level():
    assert read_answer(UNITS, NOT_SURE) == ("A2", True)
