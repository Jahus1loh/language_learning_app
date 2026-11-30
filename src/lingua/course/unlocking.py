"""Decides what a learner may open. Units unlock one by one: the first is
always open, the next opens when the previous unit's test is passed. A
unit's test opens once every lesson of that unit is completed."""
from dataclasses import dataclass


@dataclass
class LearnerProgress:
    lessons: dict  # lesson_id -> {best_score, total}
    tests: dict    # unit_id -> {passed, best_score, total, attempts}


def unit_passed(unit, progress):
    return bool(progress.tests.get(unit["id"], {}).get("passed"))


def unit_unlocked(units, index, progress):
    return index == 0 or unit_passed(units[index - 1], progress)


def lessons_done(unit, progress):
    return sum(lesson["id"] in progress.lessons for lesson in unit["lessons"])


def test_ready(unit, progress):
    return bool(unit["test"]) and lessons_done(unit, progress) == len(unit["lessons"])


def unit_status(units, index, progress):
    unit, unlocked = units[index], unit_unlocked(units, index, progress)
    return {"unit": unit, "unlocked": unlocked, "done": lessons_done(unit, progress),
            "test_unlocked": unlocked and test_ready(unit, progress),
            "passed": unit_passed(unit, progress), "result": progress.tests.get(unit["id"])}


def course_status(units, progress):
    """One status dict per unit, in course order."""
    return [unit_status(units, index, progress) for index in range(len(units))]


def status_of(statuses, unit_id):
    return next((status for status in statuses if status["unit"]["id"] == unit_id), None)


def current_unit(statuses):
    """The first unlocked unit whose test is not passed yet (None when all passed)."""
    return next((s["unit"] for s in statuses if s["unlocked"] and not s["passed"]), None)


def course_summary(statuses):
    return {"units_passed": sum(s["passed"] for s in statuses), "units_total": len(statuses),
            "lessons_done": sum(s["done"] for s in statuses),
            "lessons_total": sum(len(s["unit"]["lessons"]) for s in statuses),
            "current_unit": current_unit(statuses)}
