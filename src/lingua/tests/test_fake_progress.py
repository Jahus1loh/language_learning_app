from src.lingua.tests.fakes import FakeProgress


def test_lesson_keeps_best_score():
    fake = FakeProgress()
    fake.save_lesson_result(1, "food-a2", 5, 6)
    fake.save_lesson_result(1, "food-a2", 2, 6)
    assert fake.lesson_results(1)["food-a2"]["best_score"] == 5
    assert fake.lesson_results(2) == {}


def test_unit_results_remember_any_pass():
    fake = FakeProgress()
    fake.save_test_attempt(1, "u1", 9, 10, True)
    fake.save_test_attempt(1, "u1", 3, 10, False)
    assert fake.unit_test_results(1)["u1"] == {"passed": True, "best_score": 9,
                                               "total": 10, "attempts": 2}
