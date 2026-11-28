from src.lingua.course.grading import check, grade, normalize, passed

CHOICE = {"id": "q1", "prompt": "?", "options": ["a", "b"], "answer": 1}
GAP = {"id": "q2", "sentence": "I ___ tea.", "answer": "drink"}
TRANSLATE = {"id": "q3", "source": "Dzień dobry", "answers": ["Good morning", "Hello"]}
PAIR = {"id": "p1", "left": "pies", "right": "dog"}


def test_normalize_ignores_case_punctuation_and_spaces():
    assert normalize("  I’m   FINE! ") == "i'm fine"
    assert normalize(None) == ""


def test_choice_compares_option_index():
    assert check(CHOICE, "1") and not check(CHOICE, "0") and not check(CHOICE, "x")


def test_text_answers_accept_any_listed_variant():
    assert check(GAP, " Drink ") and not check(GAP, "drinks")
    assert check(TRANSLATE, "hello!") and check(PAIR, "Dog")


def test_grade_marks_missing_answers_wrong():
    assert grade([CHOICE, GAP], {"q1": 1}) == {"q1": True, "q2": False}


def test_pass_mark_is_eighty_percent():
    assert passed(8, 10) and not passed(7, 10) and not passed(0, 0)
