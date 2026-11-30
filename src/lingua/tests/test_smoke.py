LESSON_PAGES = ["/home", "/home?tab=test", "/flashcards/food-a2", "/grammar/some-any-a2", "/quiz/cafe-quiz-a2", "/matching/routine-match-a2",
                "/reading/market-b1"]


def test_pages_load_when_logged_in(logged_in_client):
    for url in LESSON_PAGES:
        assert logged_in_client.get(url).status_code == 200, url


def test_pages_redirect_anonymous_users_to_login(client):
    for url in LESSON_PAGES:
        response = client.get(url)
        assert response.status_code == 302 and response.location == "/", url


def test_reading_scores_answers(logged_in_client):
    response = logged_in_client.post("/reading/market-b1", data={"q1": 1, "q2": 2, "q3": 0})
    assert b"3 of 3" in response.data


def test_unknown_lesson_is_404(logged_in_client):
    assert logged_in_client.get("/reading/nope").status_code == 404
