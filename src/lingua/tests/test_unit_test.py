import pytest

from src.lingua.content import store

UNIT, URL = "a2-everyday-life", "/test/a2-everyday-life"


def correct_answer(question):
    if "options" in question:
        return question["answer"]
    return question.get("answers", [question.get("answer")])[0]


@pytest.fixture
def answers(app):
    with app.app_context():
        questions = store().unit(UNIT)["test"]["questions"]
    return {q["id"]: correct_answer(q) for q in questions}


@pytest.fixture
def ready_client(app, logged_in_client, progress):
    with app.app_context():
        for lesson in store().unit(UNIT)["lessons"]:
            progress.save_lesson_result(1, lesson["id"], 1, 1)
    return logged_in_client


def test_test_is_locked_until_all_lessons_are_done(logged_in_client):
    assert logged_in_client.get(URL).location == "/home"


def test_passing_test_unlocks_next_unit(ready_client, progress, answers):
    page = ready_client.post(URL, data=answers).data.decode()
    assert "Passed!" in page and "Travel &amp; holidays" in page
    assert progress.unit_test_results(1)[UNIT]["passed"]
    assert ready_client.get("/ordering/travel-questions-b1").status_code == 200


def test_seventy_percent_is_not_enough(ready_client, progress, answers):
    page = ready_client.post(URL, data={**answers, "q1": 0, "q2": "x", "q3": "x"}).data
    assert b"Not passed yet" in page and b"7 of 10" in page
    assert not progress.unit_test_results(1)[UNIT]["passed"]


def test_test_tab_offers_the_test_when_ready(ready_client):
    assert b"Take the test" in ready_client.get("/home?tab=test").data


def test_no_interventions_during_the_test(ready_client):
    page = ready_client.get(URL).get_data(as_text=True)
    assert "interventions.js" not in page and 'id="intervention-card"' not in page


def test_ready_test_has_the_better_later_note(ready_client):
    page = ready_client.get("/home?tab=test").get_data(as_text=True)
    assert "data-fatigue-later hidden" in page
