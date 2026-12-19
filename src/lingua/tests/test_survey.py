import json

ANSWERS = {"level": "B1", "sleepiness": "3"}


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
    response = new_learner_client.post("/survey", data=ANSWERS)
    assert response.location.endswith("/home") and levels.chosen_level(1) == "B1"
    assert logged(app)[-2] | {"t": 0} == {"kind": "level_chosen", "level": "B1",
                                          "unsure": False, "source": "survey",
                                          "account_id": 1, "t": 0}


def test_not_sure_starts_at_the_first_level(new_learner_client, levels):
    new_learner_client.post("/survey", data={**ANSWERS, "level": "not_sure"})
    assert levels.chosen_level(1) == "A2"


def test_unknown_level_shows_the_survey_again(new_learner_client, levels):
    page = new_learner_client.post("/survey", data={**ANSWERS, "level": "C2"}).get_data(as_text=True)
    assert "Please choose a level" in page and levels.chosen_level(1) is None


def test_survey_is_skipped_once_answered(logged_in_client):
    assert logged_in_client.get("/survey").location.endswith("/home")


def test_chosen_level_opens_its_lessons(new_learner_client):
    assert new_learner_client.get("/reading/krakow-trip-b1").status_code == 302
    new_learner_client.post("/survey", data=ANSWERS)
    assert new_learner_client.get("/reading/krakow-trip-b1").status_code == 200


def test_profile_shows_the_chosen_level(logged_in_client):
    page = logged_in_client.get("/profile").get_data(as_text=True)
    assert '<option value="A2" selected>' in page


def test_level_can_be_changed_on_profile(app, logged_in_client, levels):
    response = logged_in_client.post("/profile/level", data={"level": "B2"},
                                     follow_redirects=True)
    assert "Your level is now B2." in response.get_data(as_text=True)
    assert levels.chosen_level(1) == "B2" and logged(app)[-1]["source"] == "profile"


def test_unknown_level_on_profile_changes_nothing(logged_in_client, levels):
    logged_in_client.post("/profile/level", data={"level": "C2"})
    assert levels.chosen_level(1) == "A2"


def test_home_marks_the_unit_to_start_from(new_learner_client):
    new_learner_client.post("/survey", data=ANSWERS)
    page = new_learner_client.get("/home").get_data(as_text=True)
    assert page.count("Start here") == 1
    assert page.index("everyday life") < page.index("Start here") < page.index("Travel")


def test_first_survey_also_asks_for_sleepiness(new_learner_client, levels):
    page = new_learner_client.get("/survey").get_data(as_text=True)
    assert 'name="sleepiness" value="9"' in page and "Extremely alert" in page
    new_learner_client.post("/survey", data={"level": "B1"})
    assert levels.chosen_level(1) is None
