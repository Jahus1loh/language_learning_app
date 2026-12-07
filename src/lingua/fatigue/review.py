"""Lighter content for the break menu: a vocabulary deck to review instead of new material.
It is the deck the learner finished most recently (by first completion), else the
course's first deck."""
from datetime import datetime


def finished_decks(store, results):
    decks = (store.get("vocabulary", lesson_id) for lesson_id in results)
    return [deck for deck in decks if deck]


def completion_time(results, deck):
    return results[deck["id"]].get("completed_at") or datetime.min


def review_deck(store, results):
    """`results` is {lesson_id: row} from progress.lesson_results; None if there are no decks."""
    decks = finished_decks(store, results)
    if decks:
        return max(decks, key=lambda deck: completion_time(results, deck))
    course_decks = store.all("vocabulary")
    return course_decks[0] if course_decks else None
