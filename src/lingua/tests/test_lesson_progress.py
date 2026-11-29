def test_reading_submission_is_graded_and_stored(logged_in_client, progress):
    response = logged_in_client.post("/reading/market-b1", data={"q1": 1, "q2": 0, "q3": 0})
    assert b"2 of 3" in response.data
    assert progress.lesson_results(1)["market-b1"] == {"best_score": 2, "total": 3}


def test_reading_form_carries_csrf_token(logged_in_client):
    assert b'name="csrf_token"' in logged_in_client.get("/reading/market-b1").data


def test_flashcards_completion_is_stored(logged_in_client, progress):
    logged_in_client.post("/flashcards/food-a2/complete", json={"score": 4})
    assert progress.lesson_results(1)["food-a2"] == {"best_score": 4, "total": 6}


def test_flashcards_score_is_clamped(logged_in_client, progress):
    logged_in_client.post("/flashcards/food-a2/complete", json={"score": 99})
    assert progress.lesson_results(1)["food-a2"]["best_score"] == 6


def test_completed_lesson_shows_on_home(logged_in_client):
    logged_in_client.post("/reading/market-b1", data={"q1": 1, "q2": 2, "q3": 0})
    assert "✓ Done · best 3/3" in logged_in_client.get("/home").data.decode()


def test_grammar_gaps_are_graded_and_stored(logged_in_client, progress):
    answers = {"g1": "Some", "g2": "any", "g3": "much", "g4": "much", "g5": "any", "g6": "some"}
    response = logged_in_client.post("/grammar/some-any-a2", data=answers)
    assert b"5 of 6" in response.data and b"Correct answer: many" in response.data
    assert progress.lesson_results(1)["some-any-a2"]["best_score"] == 5
