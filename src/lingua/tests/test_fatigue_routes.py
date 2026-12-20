import json

from src.lingua.tests.fakes import FakeThread

ANSWER = {"kind": "item_answered", "activity": "reading", "item": "q1", "ms": 1500}


def test_status_needs_login(client):
    assert client.get("/api/fatigue/status").status_code == 302


def test_nothing_known_before_the_first_answer(logged_in_client):
    status = logged_in_client.get("/api/fatigue/status").get_json()
    assert status == {"level": None, "score": None, "camera": None, "behaviour": None,
                      "intervention": None, "camera_on": False}


def test_answers_alone_give_a_level(logged_in_client):
    logged_in_client.post("/api/events", json=ANSWER)
    status = logged_in_client.get("/api/fatigue/status").get_json()
    assert status["level"] == "low" and status["camera"] is None


def test_camera_minute_is_used_when_the_camera_runs(app, vision_store, logged_in_client):
    thread = FakeThread()
    thread.minute = ({"ear": 0.2, "blinks_per_minute": 30.0, "perclos": 40.0, "yawns_per_minute": 3.0},
                     {"ear": 0.3, "blinks_per_minute": 15.0, "perclos": 5.0, "yawns_per_minute": 0.0})
    app.extensions["vision_monitor"].start_thread = lambda app, account_id: thread
    logged_in_client.post("/api/vision/consent")
    logged_in_client.post("/api/vision/start")
    status = logged_in_client.get("/api/fatigue/status").get_json()
    assert status["camera_on"] and status["camera"] == 1.0 and status["level"] == "high"


def test_camera_panel_has_the_fatigue_box(logged_in_client):
    page = logged_in_client.get("/home").get_data(as_text=True)
    assert 'id="fatigue"' in page and "fatigue.js" in page


def test_learning_pages_can_show_interventions(logged_in_client):
    page = logged_in_client.get("/reading/market-b1").get_data(as_text=True)
    assert 'id="intervention-dialog"' in page and "interventions.js" in page


def logged(app):
    path = app.config["DATA_DIR"] / "events.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_fatigue_timeline_is_logged_but_not_scored(app, accounts, logged_in_client):
    logged_in_client.post("/api/events", json=ANSWER)
    logged_in_client.get("/api/fatigue/status")
    logged_in_client.get("/api/fatigue/status")
    kinds = [line["kind"] for line in logged(app)]
    assert kinds == ["session_started", "item_answered", "fatigue_level_changed",
                     "fatigue_sample"]
    account_id = accounts.get_account("tester")["id"]
    scored = app.extensions["fatigue_learners"].of(account_id).event_list()
    assert [event["kind"] for event in scored] == ["item_answered"]
