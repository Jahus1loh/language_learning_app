from src.lingua.modules.matching import shuffled_choices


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


def test_quiz_answers_are_graded_and_stored(logged_in_client, progress):
    answers = {"q1": 0, "q2": 1, "q3": 0, "q4": 1, "q5": 0}
    assert b"4 of 5" in logged_in_client.post("/quiz/cafe-quiz-a2", data=answers).data
    assert progress.lesson_results(1)["cafe-quiz-a2"]["best_score"] == 4


def test_matching_pairs_are_graded_and_stored(logged_in_client, progress):
    answers = {"m1": "wstawać", "m2": "brać prysznic", "m3": "robić zakupy"}
    response = logged_in_client.post("/matching/routine-match-a2", data=answers)
    assert "2 of 6" in response.data.decode()
    assert progress.lesson_results(1)["routine-match-a2"]["best_score"] == 2



def test_matching_choices_are_shuffled_the_same_way_each_time():
    lesson = {"id": "x", "pairs": [{"right": word} for word in "abcdefgh"]}
    first = shuffled_choices(lesson)["choices"]
    assert first == shuffled_choices(lesson)["choices"] and sorted(first) == list("abcdefgh")


def test_ordering_needs_unit_one_passed_then_grades(logged_in_client, progress):
    url = "/ordering/travel-questions-b1"
    assert logged_in_client.get(url).location == "/home"
    progress.save_test_attempt(1, "a2-everyday-life", 10, 10, True)
    answers = {"o1": "have you ever been to spain", "o6": "When the bus arrived, we were waiting"}
    assert b"2 of 6" in logged_in_client.post(url, data=answers).data


def test_translation_accepts_listed_variants(logged_in_client, progress):
    progress.save_test_attempt(1, "a2-everyday-life", 10, 10, True)
    answers = {"t2": "when is breakfast", "t5": "I would like to check out", "t1": "I have room"}
    response = logged_in_client.post("/translation/hotel-translation-b1", data=answers)
    assert b"2 of 5" in response.data
    assert progress.lesson_results(1)["hotel-translation-b1"]["best_score"] == 2
