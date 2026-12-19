import json

from src.lingua.survey.sleepiness import kss_options, read_rating


def logged(app):
    path = app.config["DATA_DIR"] / "events.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_scale_has_nine_steps_labelled_on_odd_ones():
    options = kss_options()
    assert [option["value"] for option in options] == list(range(1, 10))
    assert options[0]["label"] == "Extremely alert" and options[1]["label"] == ""


def test_rating_must_be_a_step_of_the_scale():
    assert read_rating("7") == 7
    assert read_rating("0") is None and read_rating("ten") is None


def test_every_login_asks_for_sleepiness(new_learner_client, levels):
    levels.save_level(1, "A2")
    assert new_learner_client.get("/home").location.endswith("/sleepiness")


def test_rating_is_logged_once_per_login(app, new_learner_client, levels):
    levels.save_level(1, "A2")
    response = new_learner_client.post("/sleepiness", data={"sleepiness": "6"})
    assert response.location.endswith("/home")
    assert logged(app)[-1] | {"t": 0, "session_id": "s"} == {
        "kind": "sleepiness_rated", "rating": 6, "moment": "login",
        "device": "test", "account_id": 1, "session_id": "s", "t": 0}
    assert new_learner_client.get("/sleepiness").location.endswith("/home")


def test_missing_rating_asks_again(new_learner_client, levels):
    levels.save_level(1, "A2")
    page = new_learner_client.post("/sleepiness", data={}).get_data(as_text=True)
    assert "Please rate how sleepy" in page


def test_first_survey_counts_as_the_login_rating(new_learner_client):
    new_learner_client.post("/survey", data={"level": "A2", "sleepiness": "2"})
    assert new_learner_client.get("/home").status_code == 200
