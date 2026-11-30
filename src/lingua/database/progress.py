"""Stores which lessons a learner finished and how their unit tests went."""
from src.lingua.database.db import execute, fetch_all


def save_lesson_result(account_id, lesson_id, score, total):
    """Mark the lesson as completed, keeping the best score so far."""
    execute("upsert_lesson_progress", (account_id, lesson_id, score, total))


def lesson_results(account_id):
    """{lesson_id: row} for every lesson the learner completed."""
    rows = fetch_all("select_lesson_progress", (account_id,))
    return {row["lesson_id"]: row for row in rows}


def save_test_attempt(account_id, unit_id, score, total, passed):
    execute("insert_test_attempt", (account_id, unit_id, score, total, passed))


def unit_test_results(account_id):
    """{unit_id: {passed, best_score, total, attempts}} for every attempted test."""
    rows = fetch_all("select_test_results", (account_id,))
    return {row["unit_id"]: row for row in rows}
