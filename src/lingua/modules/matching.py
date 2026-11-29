import random

from flask import Blueprint

from src.lingua.modules.common import form_lesson_views

TITLE, TYPE = "Matching", "matching"
BLURB = "Match each word with its translation."
bp = Blueprint("matching", __name__, url_prefix="/matching")


def shuffled_choices(lesson):
    """Right-hand words in a stable shuffled order (same on every page load)."""
    rights = [pair["right"] for pair in lesson["pairs"]]
    return {"choices": random.Random(lesson["id"]).sample(rights, len(rights))}


form_lesson_views(bp, TYPE, "matching.html", context=shuffled_choices)
