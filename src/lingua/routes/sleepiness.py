"""Sleepiness rating (KSS) at every login, to check the fatigue score in the pilot."""
from flask import Blueprint, redirect, render_template, request, session, url_for

from src.lingua import events
from src.lingua.survey.sleepiness import kss_options, read_rating
from src.lingua.validators import login_required

bp = Blueprint("sleepiness", __name__)
RATED_KEY = "sleepiness_rated"  # set in the login session, so every new login asks again
RATE_MSG = "Please rate how sleepy you feel right now."


def rating_needed():
    return not session.get(RATED_KEY)


def save_rating(rating):
    """Logged, not scored, so it never opens an idle pause."""
    events.log_only("sleepiness_rated", rating=rating, moment="login")
    session[RATED_KEY] = True


def show_rating(msg=""):
    return render_template("sleepiness.html", kss=kss_options(), msg=msg)


def rating_post():
    rating = read_rating(request.form.get("sleepiness", ""))
    if rating is None:
        return show_rating(RATE_MSG)
    save_rating(rating)
    return redirect(url_for("main.home"))


@bp.route("/sleepiness", methods=["GET", "POST"])
@login_required
def sleepiness():
    if not rating_needed():
        return redirect(url_for("main.home"))
    if request.method == "POST":
        return rating_post()
    return show_rating()
