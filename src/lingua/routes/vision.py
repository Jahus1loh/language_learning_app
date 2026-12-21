"""Camera monitoring API for the navbar indicator, and consent withdrawal (stage E2)."""
import mysql.connector
from flask import Blueprint, current_app, flash, redirect, session, url_for

from src.lingua import vision
from src.lingua.config.settings import section
from src.lingua.database import vision as vision_db
from src.lingua.validators import login_required
from src.lingua.vision.monitor import CameraBusyError, CameraUnavailableError, Monitor
from src.lingua.vision.session import start_camera_session

bp = Blueprint("vision", __name__)
NO_CONSENT_MSG = "Give your consent before turning the camera on."
BUSY_MSG = "The camera is in use by another session."
WITHDRAWN_MSG = "Consent withdrawn. Your camera data has been deleted."


def init_vision(app, start_thread=start_camera_session):
    app.extensions["vision_monitor"] = Monitor(start_thread)
    close_stale_sessions(app)


def close_stale_sessions(app):
    """No camera runs yet when the app starts, so every open session is a leftover."""
    try:
        with app.app_context():
            closed = vision_db.close_open_sessions()
    except mysql.connector.Error as error:
        return app.logger.warning("Could not close stale camera sessions: %s", error)
    if closed:
        app.logger.info("Closed %d camera session(s) left open by a restart.", closed)


@bp.app_context_processor
def vision_settings():
    settings = section("vision")
    return {"vision_poll_ms": settings["poll_interval_ms"],
            "vision_tolerance": settings["arrow_tolerance"],
            "vision_window_seconds": settings["summary_interval_seconds"],
            "vision_calibration_seconds": settings["calibration_seconds"]}


def monitor():
    return current_app.extensions["vision_monitor"]


def stop_camera(account_id):
    """Used on logout too, so the camera never outlives the login."""
    monitor().stop(account_id)


@bp.get("/api/vision/status")
@login_required
def status():
    account_id = session["id"]
    return {**monitor().status(account_id), "available": vision.available(),
            "consent": vision_db.has_consent(account_id)}


@bp.post("/api/vision/consent")
@login_required
def consent():
    vision_db.give_consent(session["id"])
    return "", 204


def _start(account_id):
    try:
        monitor().start(current_app._get_current_object(), account_id)
    except CameraBusyError:
        return {"error": BUSY_MSG}, 409
    except CameraUnavailableError as error:
        return {"error": str(error)}, 503
    return monitor().status(account_id)


@bp.post("/api/vision/start")
@login_required
def start():
    if not vision_db.has_consent(session["id"]):
        return {"error": NO_CONSENT_MSG}, 403
    return _start(session["id"])


@bp.post("/api/vision/stop")
@login_required
def stop():
    stop_camera(session["id"])
    return "", 204


@bp.post("/profile/vision/withdraw")
@login_required
def withdraw():
    stop_camera(session["id"])
    vision_db.withdraw_consent(session["id"])
    flash(WITHDRAWN_MSG)
    return redirect(url_for("auth.profile"))
