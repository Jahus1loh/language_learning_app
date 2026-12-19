import json

from src.lingua.content import store

SUMMARY = {"kind": "activity_summary", "mouse_px": 420, "clicks": 2, "keys": 5,
           "scrolls": 1, "touches": 0, "seconds": 15.0, "page": "/home", "visible": True}


def logged(app):
    path = app.config["DATA_DIR"] / "events.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def scored(app, accounts):
    account_id = accounts.get_account("tester")["id"]
    return app.extensions["fatigue_learners"].of(account_id).event_list()


def test_activity_summary_is_logged_but_not_scored(app, accounts, logged_in_client):
    logged_in_client.post("/api/events", json=SUMMARY)
    line = logged(app)[-1]
    assert line["kind"] == "activity_summary" and line["mouse_px"] == 420
    assert scored(app, accounts) == []


def test_pages_send_activity_every_summary_interval(logged_in_client):
    page = logged_in_client.get("/home").get_data(as_text=True)
    assert 'activity.js" data-summary-ms="15000"' in page


def test_inactivity_is_logged_but_not_scored(app, accounts, logged_in_client):
    logged_in_client.post("/api/events", json={"kind": "inactivity_started", "nudge_shown": True})
    logged_in_client.post("/api/events", json={"kind": "inactivity_ended", "seconds": 75,
                                               "back_by": "mousemove", "nudge_shown": True})
    assert [line["kind"] for line in logged(app)][-2:] == ["inactivity_started",
                                                           "inactivity_ended"]
    assert scored(app, accounts) == []


def test_learning_pages_have_the_still_there_card(logged_in_client):
    page = logged_in_client.get("/home").get_data(as_text=True)
    assert 'id="still-there"' in page and 'data-inactive-ms="60000"' in page
    assert page.index('id="still-there"') < page.index("inactivity.js")


def test_unit_tests_never_show_the_card(app, logged_in_client, progress):
    with app.app_context():
        for lesson in store().unit("a2-everyday-life")["lessons"]:
            progress.save_lesson_result(1, lesson["id"], 1, 1)
    page = logged_in_client.get("/test/a2-everyday-life").get_data(as_text=True)
    assert 'id="still-there"' not in page and "inactivity.js" in page
