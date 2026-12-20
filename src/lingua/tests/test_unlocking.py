from src.lingua.course.unlocking import (
    LearnerProgress,
    course_status,
    course_summary,
    status_of,
)

UNITS = [
    {"id": "u1", "level": "A2", "lessons": [{"id": "l1"}, {"id": "l2"}], "test": {"id": "t1"}},
    {"id": "u2", "level": "B1", "lessons": [{"id": "l3"}], "test": {"id": "t2"}},
    {"id": "u3", "level": "B2", "lessons": [{"id": "l4"}], "test": {"id": "t3"}},
]


def statuses(lessons=(), passed_units=(), level=None):
    tests = {unit_id: {"passed": True} for unit_id in passed_units}
    progress = LearnerProgress({lesson: {} for lesson in lessons}, tests, level)
    return course_status(UNITS, progress)


def unlocked(all_statuses):
    return [status["unit"]["id"] for status in all_statuses if status["unlocked"]]


def test_new_learner_sees_only_first_unit():
    first, second, _ = statuses()
    assert first["unlocked"] and not second["unlocked"]
    assert not first["test_unlocked"]


def test_test_opens_after_all_lessons():
    assert not statuses(lessons=["l1"])[0]["test_unlocked"]
    assert statuses(lessons=["l1", "l2"])[0]["test_unlocked"]


def test_passing_a_test_unlocks_next_unit():
    second = status_of(statuses(lessons=["l1", "l2"], passed_units=["u1"]), "u2")
    assert second["unlocked"] and second["done"] == 0


def test_summary_counts_progress_and_current_unit():
    summary = course_summary(statuses(lessons=["l1", "l2"], passed_units=["u1"]))
    assert summary["units_passed"] == 1 and summary["lessons_done"] == 2
    assert summary["lessons_total"] == 4 and summary["current_unit"]["id"] == "u2"


def test_chosen_level_opens_units_up_to_it():
    assert unlocked(statuses(level="A2")) == ["u1"]
    assert unlocked(statuses(level="B1")) == ["u1", "u2"]
    assert unlocked(statuses(level="B2")) == ["u1", "u2", "u3"]


def test_units_above_the_level_still_need_the_test():
    assert unlocked(statuses(passed_units=["u2"], level="B1")) == ["u1", "u2", "u3"]


def test_learner_starts_at_the_chosen_level():
    assert course_summary(statuses(level="B1"))["current_unit"]["id"] == "u2"
