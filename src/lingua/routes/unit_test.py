"""The test at the end of each unit. Passing it unlocks the next unit."""
from flask import Blueprint, abort, render_template, request, session

from src.lingua import events
from src.lingua.content import store
from src.lingua.course.access import ensure_test_open
from src.lingua.course.grading import PASS_THRESHOLD, grade, passed
from src.lingua.database import progress
from src.lingua.modules.common import seeded_shuffle
from src.lingua.validators import login_required

bp = Blueprint("unit_test", __name__, url_prefix="/test")


def open_test(unit_id):
    unit = store().unit(unit_id)
    if not unit or not unit["test"]:
        abort(404)
    ensure_test_open(unit_id)
    return unit


def next_unit(unit):
    units = store().units
    position = units.index(unit)
    return units[position + 1] if position + 1 < len(units) else None


def scrambled_words(test):
    order_questions = (q for q in test["questions"] if q["kind"] == "order")
    return {q["id"]: seeded_shuffle(q["words"], q["id"]) for q in order_questions}


def save_attempt(unit, result):
    score, total, ok = result["score"], result["total"], result["passed"]
    progress.save_test_attempt(session["id"], unit["id"], score, total, ok)
    events.record("test_submitted", unit=unit["id"], score=score, total=total, passed=ok)


def grade_test(unit, answers):
    marks = grade(unit["test"]["questions"], answers)
    score, total = sum(marks.values()), len(marks)
    result = {"marks": marks, "answers": answers, "score": score, "total": total}
    result["passed"] = passed(score, total)
    save_attempt(unit, result)
    return result


def page(unit, result):
    return render_template("unit_test.html", unit=unit, test=unit["test"], result=result,
                           scrambled=scrambled_words(unit["test"]), next_unit=next_unit(unit),
                           pass_percent=round(PASS_THRESHOLD * 100))


@bp.get("/<unit_id>")
@login_required
def take(unit_id):
    return page(open_test(unit_id), None)


@bp.post("/<unit_id>")
@login_required
def submit(unit_id):
    unit = open_test(unit_id)
    return page(unit, grade_test(unit, request.form))
