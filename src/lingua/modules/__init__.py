"""A learning module = a file with TITLE, TYPE (lesson type in the JSON),
BLURB and a Flask blueprint `bp` whose `lesson` view shows one lesson.
Add it to REGISTRY and its lessons become clickable in the course."""
from flask import url_for

from src.lingua.modules import (
    flashcards,
    grammar,
    matching,
    ordering,
    quiz,
    reading,
    translation,
)

REGISTRY = [flashcards, grammar, matching, ordering, quiz, reading, translation]
BY_TYPE = {module.TYPE: module for module in REGISTRY}


def lesson_url(lesson):
    module = BY_TYPE.get(lesson["type"])
    return url_for(f"{module.bp.name}.lesson", lesson_id=lesson["id"]) if module else None


def type_title(lesson):
    module = BY_TYPE.get(lesson["type"])
    return module.TITLE if module else lesson["type"].title()
