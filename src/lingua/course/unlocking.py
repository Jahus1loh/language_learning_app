"""Decides what a learner may open. Units unlock one by one: the first is
always open, the next opens when the previous unit's test is passed. Units up
to the level chosen in the first-login survey are open from the start. A
unit's test opens once every lesson of that unit is completed."""
from dataclasses import dataclass


@dataclass
class LearnerProgress:
    lessons: dict  # lesson_id -> {best_score, total}
    tests: dict    # unit_id -> {passed, best_score, total, attempts}
    level: str | None = None  # chosen in the survey, e.g. "B1"


def course_levels(units):
    """Levels in course order, each once (e.g. ["A2", "B1", "B2"])."""
    return list(dict.fromkeys(unit["level"] for unit in units))


def level_rank(units, level):
    """Position of the level in the course, -1 when it is unknown (no survey answer)."""
    levels = course_levels(units)
    return levels.index(level) if level in levels else -1


def within_level(units, unit, level):
    return level_rank(units, unit["level"]) <= level_rank(units, level)


def below_level(units, unit, level):
    return level_rank(units, unit["level"]) < level_rank(units, level)


def unit_passed(unit, progress):
    return bool(progress.tests.get(unit["id"], {}).get("passed"))


def unit_unlocked(units, index, progress):
    if index == 0 or within_level(units, units[index], progress.level):
        return True
    return unit_passed(units[index - 1], progress)


def lessons_done(unit, progress):
    return sum(lesson["id"] in progress.lessons for lesson in unit["lessons"])


def test_ready(unit, progress):
    return bool(unit["test"]) and lessons_done(unit, progress) == len(unit["lessons"])


def unit_status(units, index, progress):
    unit, unlocked = units[index], unit_unlocked(units, index, progress)
    return {"unit": unit, "unlocked": unlocked, "done": lessons_done(unit, progress),
            "test_unlocked": unlocked and test_ready(unit, progress),
            "passed": unit_passed(unit, progress), "result": progress.tests.get(unit["id"]),
            "below_level": below_level(units, unit, progress.level)}


def course_status(units, progress):
    """One status dict per unit, in course order."""
    return [unit_status(units, index, progress) for index in range(len(units))]


def status_of(statuses, unit_id):
    return next((status for status in statuses if status["unit"]["id"] == unit_id), None)


def is_current(status):
    return status["unlocked"] and not status["passed"] and not status["below_level"]


def current_unit(statuses):
    """The first open unit at or above the chosen level whose test is not passed yet
    (None when all are passed)."""
    return next((status["unit"] for status in statuses if is_current(status)), None)


def course_summary(statuses):
    return {"units_passed": sum(s["passed"] for s in statuses), "units_total": len(statuses),
            "lessons_done": sum(s["done"] for s in statuses),
            "lessons_total": sum(len(s["unit"]["lessons"]) for s in statuses),
            "current_unit": current_unit(statuses)}
