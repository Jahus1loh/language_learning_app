from src.lingua.course.unlocking import (
    LearnerProgress,
    course_status,
    course_summary,
    status_of,
)

UNITS = [
    {"id": "u1", "lessons": [{"id": "l1"}, {"id": "l2"}], "test": {"id": "t1"}},
    {"id": "u2", "lessons": [{"id": "l3"}], "test": {"id": "t2"}},
]


def statuses(lessons=(), passed_units=()):
    tests = {unit_id: {"passed": True} for unit_id in passed_units}
    progress = LearnerProgress({lesson: {} for lesson in lessons}, tests)
    return course_status(UNITS, progress)


def test_new_learner_sees_only_first_unit():
    first, second = statuses()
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
    assert summary["lessons_total"] == 3 and summary["current_unit"]["id"] == "u2"
