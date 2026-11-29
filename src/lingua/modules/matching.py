from flask import Blueprint

from src.lingua.modules.common import form_lesson_views, seeded_shuffle

TITLE, TYPE = "Matching", "matching"
BLURB = "Match each word with its translation."
bp = Blueprint("matching", __name__, url_prefix="/matching")


def shuffled_choices(lesson):
    """Right-hand words in a stable shuffled order (same on every page load)."""
    rights = [pair["right"] for pair in lesson["pairs"]]
    return {"choices": seeded_shuffle(rights, lesson["id"])}


form_lesson_views(bp, TYPE, "matching.html", context=shuffled_choices)
