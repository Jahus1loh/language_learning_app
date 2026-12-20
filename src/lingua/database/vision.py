"""Stores camera-monitoring consent, sessions, baselines and metrics averaged over short windows."""
from src.lingua.database.db import execute, fetch_all, insert
from src.lingua.vision.window import METRICS


def metric_values(means):
    """Metric means in column order; all None when no face was seen."""
    means = means or {}
    return tuple(means.get(name) for name in METRICS)


def has_consent(account_id):
    return bool(fetch_all("select_vision_consent", (account_id,)))


def give_consent(account_id):
    execute("insert_vision_consent", (account_id,))


def withdraw_consent(account_id):
    """Forget the consent and delete every stored camera measurement (RODO art. 17)."""
    execute("delete_vision_sessions", (account_id,))
    execute("delete_vision_consent", (account_id,))


def start_session(account_id):
    return insert("insert_vision_session", (account_id,))


def end_session(session_id):
    execute("end_vision_session", (session_id,))


def close_open_sessions():
    """Close sessions left open by a restart or crash; returns how many there were."""
    return execute("close_open_vision_sessions", ())


def save_baseline(session_id, baseline):
    execute("update_vision_baseline", (*metric_values(baseline), session_id))


def save_window(session_id, summary):
    counts = (summary["window_seconds"], summary["frames"], summary["face_coverage"], summary["yawns"])
    execute("insert_vision_metrics", (session_id, *counts, *metric_values(summary["means"])))
