from src.lingua.config.settings import section
from src.lingua.fatigue.warmup import warmup

COUNT = section("fatigue")["interventions"]["warmup_cards"]
DECK = {"id": "food", "title": "Food", "cards": [
    {"id": f"c{number}", "front": f"word{number}", "back": f"słowo{number}"} for number in range(6)]}
OTHER = {"id": "travel", "title": "Travel", "cards": [{"id": "t1", "front": "train", "back": "pociąg"}]}


class FakeStore:
    def all(self, kind):
        return [OTHER, DECK]

    def get(self, kind, lesson_id):
        return {"food": DECK, "travel": OTHER}.get(lesson_id)


def card(card_id, known, deck="food"):
    return {"kind": "card_answered", "deck": deck, "card": card_id, "known": known, "t": 0.0}


def test_uses_the_last_practised_deck():
    events = [card("t1", True, deck="travel"), card("c1", False)]
    assert warmup(FakeStore(), events)["title"] == "Food"


def test_known_cards_come_first():
    events = [card("c4", True), card("c0", False)]
    assert warmup(FakeStore(), events)["cards"][0] == {"front": "word4", "back": "słowo4"}


def test_at_most_the_configured_number_of_cards():
    assert len(warmup(FakeStore(), [card("c1", True)])["cards"]) == COUNT


def test_first_deck_when_no_cards_were_practised():
    assert warmup(FakeStore(), [])["title"] == "Travel"
