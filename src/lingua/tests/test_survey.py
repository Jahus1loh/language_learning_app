import json


def logged(app):
    path = app.config["DATA_DIR"] / "events.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_first_login_goes_to_the_survey(new_learner_client):
    response = new_learner_client.get("/home")
    assert response.status_code == 302 and response.location.endswith("/survey")


def test_survey_offers_every_course_level(new_learner_client):
    page = new_learner_client.get("/survey").get_data(as_text=True)
    assert all(f'value="{level}"' in page for level in ("A2", "B1", "B2", "not_sure"))


def test_chosen_level_is_stored_and_logged(app, new_learner_client, levels):
    response = new_learner_client.post("/survey", data={"level": "B1"})
    assert response.location.endswith("/home") and levels.chosen_level(1) == "B1"
    assert logged(app)[-1] | {"t": 0} == {"kind": "level_chosen", "level": "B1",
                                          "unsure": False, "source": "survey",
                                          "account_id": 1, "t": 0}


def test_not_sure_starts_at_the_first_level(new_learner_client, levels):
    new_learner_client.post("/survey", data={"level": "not_sure"})
    assert levels.chosen_level(1) == "A2"


def test_unknown_level_shows_the_survey_again(new_learner_client, levels):
    page = new_learner_client.post("/survey", data={"level": "C2"}).get_data(as_text=True)
    assert "Please choose a level" in page and levels.chosen_level(1) is None


def test_survey_is_skipped_once_answered(logged_in_client):
    assert logged_in_client.get("/survey").location.endswith("/home")


def test_chosen_level_opens_its_lessons(new_learner_client):
    assert new_learner_client.get("/reading/krakow-trip-b1").status_code == 302
    new_learner_client.post("/survey", data={"level": "B1"})
    assert new_learner_client.get("/reading/krakow-trip-b1").status_code == 200
