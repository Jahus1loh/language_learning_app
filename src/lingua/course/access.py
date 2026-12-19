"""Flask-side helpers: the logged-in learner's progress and lock checks."""
from flask import flash, redirect, session, url_for

from src.lingua.content import store
from src.lingua.course.unlocking import LearnerProgress, course_status, status_of
from src.lingua.database import levels, progress

LOCKED_UNIT_MSG = "Pass the previous unit's test to open this unit."
LOCKED_TEST_MSG = "Complete every lesson of this unit to unlock its test."


class LockedError(Exception):
    """The learner tried to open a unit, lesson or test that is still locked."""


def current_progress():
    account_id = session["id"]
    lessons, tests = progress.lesson_results(account_id), progress.unit_test_results(account_id)
    return LearnerProgress(lessons, tests, levels.chosen_level(account_id))


def current_statuses(learner=None):
    return course_status(store().units, learner or current_progress())


def open_unit_status(unit_id):
    status = status_of(current_statuses(), unit_id)
    if not status or not status["unlocked"]:
        raise LockedError(LOCKED_UNIT_MSG)
    return status


def ensure_lesson_open(lesson):
    open_unit_status(lesson["unit"])


def ensure_test_open(unit_id):
    if not open_unit_status(unit_id)["test_unlocked"]:
        raise LockedError(LOCKED_TEST_MSG)


def locked_redirect(error):
    flash(str(error))
    return redirect(url_for("main.home"))


def init_access(app):
    app.register_error_handler(LockedError, locked_redirect)
