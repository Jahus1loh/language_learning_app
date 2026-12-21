"""The units a simulated learner works through, and its answers to lessons and tests."""
from src.lingua.course.schema import SCHEMA

# Lesson type -> URL prefix. Matching (dropdowns) and ordering (word chips) send plain
# text in their forms too, so every lesson type can be answered.
PREFIXES = {"vocabulary": "flashcards", "quiz": "quiz", "reading": "reading",
            "grammar": "grammar", "translation": "translation", "matching": "matching",
            "ordering": "ordering"}
WRONG_TYPED_ANSWER = "no idea"


def units_from(units, level):
    """The units at the chosen level and after it, in course order (the app opens the
    first of them at once and each next one after the previous unit's test is passed)."""
    start = [unit["level"] for unit in units].index(level)
    return units[start:]


def lesson_path(lesson):
    return f"/{PREFIXES[lesson['type']]}/{lesson['id']}"


def unit_test_path(unit):
    return f"/test/{unit['id']}"


def items_of(lesson):
    return lesson[SCHEMA[lesson["type"]][0]]


def typed_answer(item):
    """The first accepted answer (a matching pair's answer is its right-hand word)."""
    return (item.get("answers") or [item.get("answer", item.get("right"))])[0]


def answer(item, correct):
    """A right or a wrong answer, as the lesson or test form would send it."""
    if "options" in item:
        index = item["answer"] if correct else (item["answer"] + 1) % len(item["options"])
        return str(index)
    return typed_answer(item) if correct else WRONG_TYPED_ANSWER
