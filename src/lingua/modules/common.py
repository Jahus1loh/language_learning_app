"""Helpers shared by every learning module."""
import random

from flask import abort, render_template, request, session

from src.lingua import events
from src.lingua.content import store
from src.lingua.course.access import ensure_lesson_open
from src.lingua.course.grading import grade
from src.lingua.course.schema import SCHEMA
from src.lingua.database import progress
from src.lingua.validators import login_required


def open_lesson(kind, lesson_id):
    """The lesson if it exists and its unit is unlocked (404 / LockedError otherwise)."""
    lesson = store().get(kind, lesson_id) or abort(404)
    ensure_lesson_open(lesson)
    return lesson


def record_lesson(lesson, score, total):
    progress.save_lesson_result(session["id"], lesson["id"], score, total)
    events.record("lesson_completed", lesson=lesson["id"], score=score, total=total)


def grade_and_record(lesson, items, answers):
    """Grade submitted answers, store the result and return it for the template."""
    marks = grade(items, answers)
    score = sum(marks.values())
    record_lesson(lesson, score, len(items))
    return {"marks": marks, "answers": answers, "score": score, "total": len(items)}


def seeded_shuffle(values, seed):
    """Shuffle in an order that is the same every time for the same seed."""
    return random.Random(seed).sample(list(values), len(values))


def _render(template, context, lesson, result):
    return render_template(template, lesson=lesson, result=result, **context(lesson))


def _lesson_views(kind, template, context):
    """The (show, submit) view functions of a lesson answered in one form."""
    def show(lesson_id):
        return _render(template, context, open_lesson(kind, lesson_id), None)

    def submit(lesson_id):
        lesson = open_lesson(kind, lesson_id)
        result = grade_and_record(lesson, lesson[SCHEMA[kind][0]], request.form)
        return _render(template, context, lesson, result)

    return show, submit


def form_lesson_views(bp, kind, template, context=lambda lesson: {}):
    """Add the two views of a lesson answered in one form: show it, grade it.
    `context(lesson)` can add extra template variables."""
    show, submit = _lesson_views(kind, template, context)
    bp.add_url_rule("/<lesson_id>", "lesson", login_required(show), methods=["GET"])
    bp.add_url_rule("/<lesson_id>", "submit", login_required(submit), methods=["POST"])
