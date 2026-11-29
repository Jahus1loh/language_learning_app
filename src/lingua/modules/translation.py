from flask import Blueprint

from src.lingua.modules.common import form_lesson_views

TITLE, TYPE = "Translation", "translation"
BLURB = "Translate short sentences into English."
bp = Blueprint("translation", __name__, url_prefix="/translation")
form_lesson_views(bp, TYPE, "translation.html")
