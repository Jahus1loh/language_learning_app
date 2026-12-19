import json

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
