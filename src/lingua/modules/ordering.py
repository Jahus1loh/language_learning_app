from flask import Blueprint

from src.lingua.modules.common import form_lesson_views, seeded_shuffle

TITLE, TYPE = "Sentence builder", "ordering"
BLURB = "Put the words in the right order."
bp = Blueprint("ordering", __name__, url_prefix="/ordering")


def scrambled_words(lesson):
    """{item_id: words in a stable shuffled order} for the word chips."""
    items = lesson["items"]
    return {"scrambled": {item["id"]: seeded_shuffle(item["words"], item["id"]) for item in items}}


form_lesson_views(bp, TYPE, "ordering.html", context=scrambled_words)
