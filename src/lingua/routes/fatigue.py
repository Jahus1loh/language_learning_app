"""Fatigue API for the camera panel and the interventions (stage E3). Works with the
camera off too, then only the learner's answers are used."""
import time

from flask import Blueprint, request, session

from src.lingua import events
from src.lingua.config.settings import section
from src.lingua.content import store
from src.lingua.database import progress
from src.lingua.fatigue.content import exercises, videos
from src.lingua.fatigue.interventions import BREAK_MENU, WELCOME_BACK
from src.lingua.fatigue.learner_state import learner_states
from src.lingua.fatigue.review import review_deck
from src.lingua.fatigue.status import camera_score, fatigue_status
from src.lingua.fatigue.warmup import warmup
from src.lingua.modules import lesson_url
from src.lingua.routes.vision import monitor
from src.lingua.validators import login_required

bp = Blueprint("fatigue", __name__)
INTERVENTION_TYPES = ("micro_exercise", "break_menu", "welcome_back")
INTERVENTION_ACTIONS = ("shown", "accepted", "dismissed", "finished")
MAX_CHOICE_LENGTH = 40
BAD_REPORT_MSG = "Unknown intervention type or action."


@bp.app_context_processor
def fatigue_settings():
    return {"fatigue_poll_ms": section("fatigue")["page"]["poll_interval_ms"]}


def rounded(status):
    """Scores to 3 decimals for the page; the level and missing scores stay as they are."""
    return {key: round(value, 3) if isinstance(value, float) else value
            for key, value in status.items()}


def current_status(account_id):
    state = learner_states().of(account_id)
    return state, fatigue_status(state, camera_score(monitor(), account_id), time.time())


def review_link():
    """The deck the break menu offers as lighter content, or None."""
    deck = review_deck(store(), progress.lesson_results(session["id"]))
    return {"id": deck["id"], "title": deck["title"], "url": lesson_url(deck)} if deck else None


def with_extras(status, state):
    """The welcome-back card needs its flashcards, the break menu a deck to review."""
    if status["intervention"] == WELCOME_BACK:
        status["warmup"] = warmup(store(), state.event_list())
    if status["intervention"] == BREAK_MENU:
        status["review"] = review_link()
    return status


def log_fatigue(state, status):
    """The regular fatigue sample and level changes, for the report (not for the score)."""
    for kind, data in state.log_lines(status, time.time()):
        events.log_only(kind, **data)


@bp.get("/api/fatigue/status")
@login_required
def status():
    account_id = session["id"]
    state, current = current_status(account_id)
    shown = rounded(with_extras(current, state))
    log_fatigue(state, shown)
    return {**shown, "camera_on": monitor().owned_by(account_id)}


@bp.get("/api/fatigue/content")
@login_required
def content():
    rest_seconds = section("fatigue")["interventions"]["rest_seconds"]
    return {"exercises": exercises(), "videos": videos(), "rest_seconds": rest_seconds}


def is_valid_report(body):
    choice = body.get("choice", "")
    return (body.get("type") in INTERVENTION_TYPES and body.get("action") in INTERVENTION_ACTIONS
            and isinstance(choice, str) and len(choice) <= MAX_CHOICE_LENGTH)


def report_intervention(body):
    """Start the cooldown on 'shown' and log the step with the fatigue at that moment."""
    state, current = current_status(session["id"])
    if body["action"] == "shown":
        state.intervention_shown(body["type"], current["level"], time.time())
    events.record(f"intervention_{body['action']}", type=body["type"],
                  choice=body.get("choice", ""), level=current["level"], score=current["score"])


@bp.post("/api/fatigue/intervention")
@login_required
def intervention():
    body = request.get_json(silent=True) or {}
    if not is_valid_report(body):
        return {"error": BAD_REPORT_MSG}, 400
    report_intervention(body)
    return "", 204
