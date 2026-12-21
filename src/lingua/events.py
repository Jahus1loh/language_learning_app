"""Learning-event log: appends JSON lines to data/events.jsonl.
These answer times and scores feed the fatigue model (stage E3)."""
import json
import time
import uuid
from pathlib import Path

from flask import Blueprint, current_app, request, session

from src.lingua.config.settings import section
from src.lingua.fatigue.learner_state import learner_states
from src.lingua.validators import login_required

bp = Blueprint("events", __name__, url_prefix="/api")
EVENTS_FILE = "events.jsonl"
# Study data only: in the fatigue score they would split the learner's pauses.
UNSCORED_KINDS = {"activity_summary", "inactivity_started", "inactivity_ended"}


def _events_path():
    folder = Path(current_app.config["DATA_DIR"])
    folder.mkdir(parents=True, exist_ok=True)
    return folder / EVENTS_FILE


def append_to_log(event):
    with _events_path().open("a", encoding="utf-8") as events_file:
        events_file.write(json.dumps(event) + "\n")


def new_event(kind, data):
    return {**data, "device": current_app.config["DEVICE_ID"], "account_id": session.get("id"),
            "session_id": session.get("session_id"), "t": time.time(), "kind": kind}


def record(kind, **data):
    """Log the event to events.jsonl and keep it for this session's fatigue score."""
    event = new_event(kind, data)
    append_to_log(event)
    learner_states().of(event["account_id"]).add_event(event)


def log_only(kind, **data):
    """Log to events.jsonl but keep it out of the fatigue score (e.g. the fatigue log
    itself, which would otherwise split the learner's pauses in two)."""
    append_to_log(new_event(kind, data))


def start_session_log():
    """A new id for this login, put on every later event, so the data splits into sessions."""
    session["session_id"] = uuid.uuid4().hex
    log_only("session_started")


@bp.post("/events")
@login_required
def post_event():
    body = request.get_json(silent=True) or {}
    kind = str(body.pop("kind", "unknown"))
    log = log_only if kind in UNSCORED_KINDS else record
    log(kind, **body)
    return "", 204


@bp.app_context_processor
def activity_settings():
    settings = section("activity")
    return {"activity_summary_ms": settings["summary_seconds"] * 1000,
            "inactive_ms": settings["inactive_seconds"] * 1000,
            "title_blink_ms": settings["title_blink_ms"]}
