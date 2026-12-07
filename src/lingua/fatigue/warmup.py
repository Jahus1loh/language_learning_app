"""Welcome-back warm-up: a few easy flashcards from the deck the learner practised last
in this login (cards they already knew come first), else from the course's first deck."""
from src.lingua.config.settings import section


def card_answers(events):
    return [event for event in events if event["kind"] == "card_answered"]


def last_deck_id(events):
    answers = card_answers(events)
    return answers[-1].get("deck") if answers else None


def known_card_ids(events, deck_id):
    return {answer.get("card") for answer in card_answers(events)
            if answer.get("deck") == deck_id and answer.get("known") is True}


def easy_cards(deck, known_ids):
    """Known cards first, at most warmup_cards of them, as front/back pairs."""
    count = section("fatigue")["interventions"]["warmup_cards"]
    ordered = sorted(deck["cards"], key=lambda card: card["id"] not in known_ids)
    return [{"front": card["front"], "back": card["back"]} for card in ordered[:count]]


def warmup_deck(store, events):
    decks = store.all("vocabulary")
    return store.get("vocabulary", last_deck_id(events)) or (decks[0] if decks else None)


def warmup(store, events):
    """{title, cards} for the welcome-back card, or None if the course has no decks."""
    deck = warmup_deck(store, events)
    if deck is None:
        return None
    return {"title": deck["title"], "cards": easy_cards(deck, known_card_ids(events, deck["id"]))}
