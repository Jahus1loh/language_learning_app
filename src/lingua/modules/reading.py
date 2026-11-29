from flask import Blueprint

from src.lingua.modules.common import form_lesson_views

TITLE, TYPE = "Reading", "reading"
BLURB = "Read a short text and answer questions."
bp = Blueprint("reading", __name__, url_prefix="/reading")
form_lesson_views(bp, TYPE, "reading.html")
