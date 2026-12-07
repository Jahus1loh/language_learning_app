ANSWER = {"kind": "item_answered", "activity": "reading", "item": "q1", "ms": 1500}


def buffered(app, accounts):
    """The events kept in memory for the test learner."""
    account_id = accounts.get_account("tester")["id"]
    return app.extensions["fatigue_learners"].of(account_id).event_list()


def test_posted_answer_is_kept_for_the_fatigue_score(app, accounts, logged_in_client):
    logged_in_client.post("/api/events", json=ANSWER)
    [event] = buffered(app, accounts)
    assert event["activity"] == "reading" and event["ms"] == 1500


def test_logout_forgets_the_session_events(app, accounts, logged_in_client):
    logged_in_client.post("/api/events", json=ANSWER)
    logged_in_client.post("/logout")
    assert buffered(app, accounts) == []


def test_new_login_starts_with_no_events(app, accounts, logged_in_client):
    """E.g. the old session expired without a logout, or a second browser logs in."""
    logged_in_client.post("/api/events", json=ANSWER)
    app.test_client().post("/", data={"username": "tester", "password": "password123"})
    assert buffered(app, accounts) == []


def test_lesson_form_says_which_activity_it_is(logged_in_client):
    page = logged_in_client.get("/reading/market-b1").get_data(as_text=True)
    assert 'data-activity="reading"' in page


def test_logout_forgets_the_held_level(app, accounts, logged_in_client):
    account_id = accounts.get_account("tester")["id"]
    app.extensions["fatigue_learners"].of(account_id).held_level("high", now=0)
    logged_in_client.post("/logout")
    assert app.extensions["fatigue_learners"].of(account_id).hold.shown is None
