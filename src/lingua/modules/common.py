"""Helpers shared by every learning module."""
from flask import abort, session

from src.lingua import events
from src.lingua.content import store
from src.lingua.course.access import ensure_lesson_open
from src.lingua.course.grading import grade
from src.lingua.database import progress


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
