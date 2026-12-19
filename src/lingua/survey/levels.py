"""The levels offered in the first-login survey, taken from the course units."""
from src.lingua.config.settings import section

NOT_SURE = "not_sure"


def course_levels(units):
    """Levels in course order, each once (e.g. ["A2", "B1", "B2"])."""
    return list(dict.fromkeys(unit["level"] for unit in units))


def topics_of(units, level):
    return ", ".join(unit["title"] for unit in units if unit["level"] == level)


def option(units, level):
    names = section("survey")["level_names"]
    return {"level": level, "name": names.get(level, level), "topics": topics_of(units, level)}


def level_options(units):
    """One {level, name, topics} per course level, for the survey page."""
    return [option(units, level) for level in course_levels(units)]


def read_answer(units, answer):
    """(level, unsure) for a survey answer, or None if it is not one of the options.
    "I'm not sure" starts the learner at the course's first level."""
    levels = course_levels(units)
    if answer == NOT_SURE:
        return levels[0], True
    return (answer, False) if answer in levels else None
