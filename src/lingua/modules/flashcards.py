from flask import Blueprint, abort, render_template

from src.lingua.content import store
from src.lingua.course.access import ensure_lesson_open
from src.lingua.validators import login_required

TITLE, TYPE = "Flashcards", "vocabulary"
BLURB = "Learn new words with two-sided cards."
bp = Blueprint("flashcards", __name__, url_prefix="/flashcards")


@bp.get("/<lesson_id>")
@login_required
def lesson(lesson_id):
    deck = store().get(TYPE, lesson_id) or abort(404)
    ensure_lesson_open(deck)
    return render_template("flashcards.html", deck=deck)
