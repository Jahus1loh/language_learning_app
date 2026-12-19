import pytest

from src.lingua.tests.builders import gap_test, vocab_lesson, write_unit


@pytest.fixture
def content_dir(tmp_path):
    root = tmp_path / "content"
    write_unit(root, "u1", 1, {"a.json": vocab_lesson("l1"), "test.json": gap_test("t1")})
    write_unit(root, "u2", 2, {"b.json": vocab_lesson("l2"), "test.json": gap_test("t2")}, "B1")
    return root


def test_learn_tab_links_open_unit_and_locks_next(logged_in_client):
    page = logged_in_client.get("/home").data.decode()
    assert 'href="/flashcards/l1"' in page and 'href="/flashcards/l2"' not in page
    assert "Pass the previous unit" in page


def test_locked_lesson_redirects_home_with_message(logged_in_client):
    response = logged_in_client.get("/flashcards/l2", follow_redirects=True)
    assert response.request.path == "/home"
    assert b"Pass the previous unit" in response.data


def test_passing_unit_test_unlocks_next_unit(logged_in_client, progress):
    progress.save_test_attempt(1, "u1", 1, 1, True)
    assert logged_in_client.get("/flashcards/l2").status_code == 200


def test_test_tab_shows_what_is_missing(logged_in_client, progress):
    assert b"0 of 1 done" in logged_in_client.get("/home?tab=test").data
    progress.save_lesson_result(1, "l1", 1, 1)
    assert b"Ready: 1 questions" in logged_in_client.get("/home?tab=test").data
