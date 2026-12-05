"""Fatigue level API for the camera panel (stage E3). Works with the camera off too,
then only the learner's answers are used."""
import time

from flask import Blueprint, session

from src.lingua.config.settings import section
from src.lingua.fatigue.learner_state import learner_states
from src.lingua.fatigue.status import camera_score, fatigue_status
from src.lingua.routes.vision import monitor
from src.lingua.validators import login_required

bp = Blueprint("fatigue", __name__)


@bp.app_context_processor
def fatigue_settings():
    return {"fatigue_poll_ms": section("fatigue")["page"]["poll_interval_ms"]}


def rounded(status):
    """Scores to 3 decimals for the page; the level and missing scores stay as they are."""
    return {key: round(value, 3) if isinstance(value, float) else value
            for key, value in status.items()}


@bp.get("/api/fatigue/status")
@login_required
def status():
    account_id = session["id"]
    camera = camera_score(monitor(), account_id)
    state = learner_states().of(account_id)
    return {**rounded(fatigue_status(state, camera, time.time())),
            "camera_on": monitor().owned_by(account_id)}
