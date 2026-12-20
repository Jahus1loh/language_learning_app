from flask import Blueprint, redirect, render_template, request, url_for

from src.lingua import modules
from src.lingua.content import store
from src.lingua.course.access import current_progress, current_statuses
from src.lingua.course.unlocking import current_unit
from src.lingua.routes.sleepiness import rating_needed
from src.lingua.routes.survey import survey_needed
from src.lingua.validators import login_required

bp = Blueprint("main", __name__)
TABS = ("learn", "test")


@bp.app_context_processor
def inject_helpers():
    return {"lesson_url": modules.lesson_url, "type_title": modules.type_title}


def selected_tab():
    tab = request.args.get("tab")
    return tab if tab in TABS else TABS[0]


def home_page(learner):
    statuses = current_statuses(learner)
    return render_template("home.html", tab=selected_tab(), statuses=statuses,
                           current=current_unit(statuses), completed=learner.lessons,
                           errors=store().errors)


def pending_question():
    """The page still to answer after login (level survey, then sleepiness), or None."""
    if survey_needed():
        return "survey.survey"
    return "sleepiness.sleepiness" if rating_needed() else None


@bp.get("/home")
@login_required
def home():
    pending = pending_question()
    if pending:
        return redirect(url_for(pending))
    return home_page(current_progress())
