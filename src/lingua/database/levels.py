"""Stores the English level each learner chose in the first-login survey."""
from src.lingua.database.db import execute, fetch_all


def chosen_level(account_id):
    """The chosen level (e.g. "B1"), or None if the survey is not done yet."""
    rows = fetch_all("select_learner_level", (account_id,))
    return rows[0]["level"] if rows else None


def save_level(account_id, level):
    """Store the level; choosing again (on the Profile page) replaces it."""
    execute("upsert_learner_level", (account_id, level))
