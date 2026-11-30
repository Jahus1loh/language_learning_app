from flask import Blueprint, render_template, request

from src.lingua.modules.common import open_lesson, record_lesson
from src.lingua.validators import login_required

TITLE, TYPE = "Flashcards", "vocabulary"
BLURB = "Learn new words with two-sided cards."
bp = Blueprint("flashcards", __name__, url_prefix="/flashcards")


@bp.get("/<lesson_id>")
@login_required
def lesson(lesson_id):
    return render_template("flashcards.html", deck=open_lesson(TYPE, lesson_id))


def known_first_try(body, total):
    """The learner's self-reported score, kept within 0..total."""
    score = body.get("score") if isinstance(body, dict) else 0
    return min(max(int(score or 0), 0), total)


@bp.post("/<lesson_id>/complete")
@login_required
def complete(lesson_id):
    deck = open_lesson(TYPE, lesson_id)
    total = len(deck["cards"])
    record_lesson(deck, known_first_try(request.get_json(silent=True), total), total)
    return "", 204
