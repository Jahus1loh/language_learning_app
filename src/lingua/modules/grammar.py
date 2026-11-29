from flask import Blueprint

from src.lingua.modules.common import form_lesson_views

TITLE, TYPE = "Grammar", "grammar"
BLURB = "Read a short rule, then fill in the gaps."
bp = Blueprint("grammar", __name__, url_prefix="/grammar")
form_lesson_views(bp, TYPE, "grammar.html")
