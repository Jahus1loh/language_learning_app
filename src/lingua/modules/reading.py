from flask import Blueprint, render_template, request

from src.lingua.modules.common import grade_and_record, open_lesson
from src.lingua.validators import login_required

TITLE, TYPE = "Reading", "reading"
BLURB = "Read a short text and answer questions."
bp = Blueprint("reading", __name__, url_prefix="/reading")


@bp.get("/<lesson_id>")
@login_required
def lesson(lesson_id):
    return render_template("reading.html", text=open_lesson(TYPE, lesson_id), result=None)


@bp.post("/<lesson_id>")
@login_required
def submit(lesson_id):
    text = open_lesson(TYPE, lesson_id)
    result = grade_and_record(text, text["questions"], request.form)
    return render_template("reading.html", text=text, result=result)
