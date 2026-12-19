import json
import time

import pytest

from src.lingua.config.settings import section
from src.lingua.tests.fakes import FakeThread

AWAY = section("fatigue")["behaviour"]["away_seconds"]
TIRED_MINUTE = ({"ear": 0.2, "blinks_per_minute": 30.0, "perclos": 40.0, "yawns_per_minute": 3.0},
                {"ear": 0.3, "blinks_per_minute": 15.0, "perclos": 5.0, "yawns_per_minute": 0.0})


@pytest.fixture
def tired_client(app, vision_store, logged_in_client):
    """A learner whose camera's last minute says 'very tired'."""
    thread = FakeThread()
    thread.minute = TIRED_MINUTE
    app.extensions["vision_monitor"].start_thread = lambda app, account_id: thread
    logged_in_client.post("/api/vision/consent")
    logged_in_client.post("/api/vision/start")
    return logged_in_client


def status(client):
    return client.get("/api/fatigue/status").get_json()


def report(client, **body):
    return client.post("/api/fatigue/intervention", json=body)


def logged_kinds(app):
    lines = (app.config["DATA_DIR"] / "events.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line)["kind"] for line in lines]


def test_high_fatigue_suggests_the_break_menu(tired_client):
    assert status(tired_client)["intervention"] == "break_menu"


def test_shown_intervention_starts_the_cooldown(tired_client):
    report(tired_client, type="break_menu", action="shown")
    assert status(tired_client)["intervention"] is None


def test_every_step_is_logged_with_the_fatigue(app, tired_client):
    for action in ("shown", "accepted", "finished"):
        report(tired_client, type="break_menu", action=action, choice="workout")
    assert logged_kinds(app) == ["session_started", "intervention_shown",
                                 "intervention_accepted", "intervention_finished"]


@pytest.mark.parametrize("body", [{"type": "nap", "action": "shown"},
                                  {"type": "break_menu", "action": "eaten"},
                                  {"type": "break_menu", "action": "shown", "choice": 5},
                                  {"type": "break_menu", "action": "shown", "choice": "x" * 41}])
def test_bad_reports_are_rejected(logged_in_client, body):
    assert report(logged_in_client, **body).status_code == 400


def test_welcome_back_after_being_away_brings_warmup_cards(app, accounts, logged_in_client):
    account_id = accounts.get_account("tester")["id"]
    old_answer = {"kind": "item_answered", "activity": "reading", "ms": 900,
                  "t": time.time() - AWAY - 1}
    app.extensions["fatigue_learners"].of(account_id).add_event(old_answer)
    current = status(logged_in_client)
    assert current["intervention"] == "welcome_back"
    assert current["warmup"]["cards"]


def test_closing_the_welcome_card_ends_the_absence(app, accounts, logged_in_client):
    account_id = accounts.get_account("tester")["id"]
    old_answer = {"kind": "item_answered", "ms": 900, "t": time.time() - AWAY - 1}
    app.extensions["fatigue_learners"].of(account_id).add_event(old_answer)
    report(logged_in_client, type="welcome_back", action="dismissed")
    assert status(logged_in_client)["intervention"] is None


def test_content_lists_exercises_videos_and_rest(logged_in_client):
    content = logged_in_client.get("/api/fatigue/content").get_json()
    assert content["exercises"] and content["videos"] and content["rest_seconds"] > 0


def test_break_menu_offers_the_completed_deck(tired_client, progress):
    progress.save_lesson_result(1, "food-a2", 5, 5)
    review = status(tired_client)["review"]
    assert review["id"] == "food-a2" and review["url"] == "/flashcards/food-a2"


def test_review_is_only_sent_with_the_break_menu(logged_in_client):
    assert "review" not in status(logged_in_client)
