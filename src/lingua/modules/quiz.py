from flask import Blueprint

from src.lingua.modules.common import form_lesson_views

TITLE, TYPE = "Quiz", "quiz"
BLURB = "Choose the right answer out of four."
bp = Blueprint("quiz", __name__, url_prefix="/quiz")
form_lesson_views(bp, TYPE, "quiz.html")
