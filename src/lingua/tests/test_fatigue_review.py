from datetime import datetime

from src.lingua.fatigue.review import review_deck

FOOD = {"id": "food", "type": "vocabulary", "title": "Food"}
TRAVEL = {"id": "travel", "type": "vocabulary", "title": "Travel"}
READING = {"id": "market", "type": "reading", "title": "Market"}


class FakeStore:
    def __init__(self):
        self.lessons = {lesson["id"]: lesson for lesson in (FOOD, TRAVEL, READING)}

    def all(self, kind):
        return [lesson for lesson in self.lessons.values() if lesson["type"] == kind]

    def get(self, kind, lesson_id):
        lesson = self.lessons.get(lesson_id)
        return lesson if lesson and lesson["type"] == kind else None


def finished(day):
    return {"best_score": 5, "total": 5, "completed_at": datetime(2026, 12, day)}


def test_most_recently_completed_deck_is_suggested():
    results = {"food": finished(1), "travel": finished(3)}
    assert review_deck(FakeStore(), results) == TRAVEL


def test_other_lesson_types_are_never_suggested():
    results = {"market": finished(5), "food": finished(1)}
    assert review_deck(FakeStore(), results) == FOOD


def test_first_deck_when_nothing_was_completed():
    assert review_deck(FakeStore(), {}) == FOOD
