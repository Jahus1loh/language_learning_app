"""First-login survey: the English level the learner wants to start from."""
from flask import Blueprint, redirect, render_template, request, session, url_for

from src.lingua import events
from src.lingua.content import store
from src.lingua.database import levels
from src.lingua.survey.levels import NOT_SURE, level_options, read_answer
from src.lingua.validators import login_required

bp = Blueprint("survey", __name__)
CHOOSE_MSG = "Please choose a level to start from."


def survey_needed():
    return levels.chosen_level(session["id"]) is None


def save_answer(level, unsure):
    """Stored for unlocking; logged (not scored, so it never opens an idle pause)."""
    levels.save_level(session["id"], level)
    events.log_only("level_chosen", level=level, unsure=unsure, source="survey")


def show_survey(msg=""):
    return render_template("survey.html", options=level_options(store().units),
                           not_sure=NOT_SURE, msg=msg)


def survey_post():
    answer = read_answer(store().units, request.form.get("level", ""))
    if answer is None:
        return show_survey(CHOOSE_MSG)
    save_answer(*answer)
    return redirect(url_for("main.home"))


@bp.route("/survey", methods=["GET", "POST"])
@login_required
def survey():
    if not survey_needed():
        return redirect(url_for("main.home"))
    if request.method == "POST":
        return survey_post()
    return show_survey()
