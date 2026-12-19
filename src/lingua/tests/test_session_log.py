import json

ANSWER = {"kind": "item_answered", "activity": "reading", "item": "q1", "ms": 1500}


def logged(app):
    path = app.config["DATA_DIR"] / "events.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def log_in(client):
    client.post("/", data={"username": "tester", "password": "password123"})


def test_events_carry_the_id_of_their_login(app, logged_in_client):
    logged_in_client.post("/api/events", json=ANSWER)
    started, answered = logged(app)
    assert started["kind"] == "session_started" and started["session_id"]
    assert started["device"] == answered["device"] == "test"
    assert answered["session_id"] == started["session_id"]


def test_logout_ends_the_session(app, logged_in_client):
    logged_in_client.post("/logout")
    started, ended = logged(app)
    assert ended["kind"] == "session_ended"
    assert ended["session_id"] == started["session_id"]


def test_every_login_gets_a_new_id(app, logged_in_client):
    logged_in_client.post("/logout")
    log_in(logged_in_client)
    ids = [line["session_id"] for line in logged(app) if line["kind"] == "session_started"]
    assert len(ids) == 2 and ids[0] != ids[1]
