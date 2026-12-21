"""The lessons a simulated learner works through, and its answers to them."""
from src.lingua.course.schema import SCHEMA

# Lesson type -> URL prefix. Matching and ordering need drag-and-drop, so they are skipped.
PREFIXES = {"vocabulary": "flashcards", "quiz": "quiz", "reading": "reading",
            "grammar": "grammar", "translation": "translation"}
WRONG_TYPED_ANSWER = "no idea"


def lessons_from(units, level):
    """Lessons the script can answer, from the units at the chosen level onwards."""
    start = [unit["level"] for unit in units].index(level)
    return [lesson for unit in units[start:] for lesson in unit["lessons"]
            if lesson["type"] in PREFIXES]


def lesson_path(lesson):
    return f"/{PREFIXES[lesson['type']]}/{lesson['id']}"


def items_of(lesson):
    return lesson[SCHEMA[lesson["type"]][0]]


def typed_answer(item):
    return (item.get("answers") or [item["answer"]])[0]


def answer(item, correct):
    """A right or a wrong answer, as the lesson form would send it."""
    if "options" in item:
        index = item["answer"] if correct else (item["answer"] + 1) % len(item["options"])
        return str(index)
    return typed_answer(item) if correct else WRONG_TYPED_ANSWER
