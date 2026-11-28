"""Checks learner answers. `passed()` is the single place that decides
whether a unit test is passed, so a different rule (e.g. hearts) can
replace it later without touching the routes."""
import re

from src.lingua.config.settings import section

PASS_THRESHOLD = section("course")["pass_threshold"]
NOT_WORD = re.compile(r"[^\w\s']")
CURLY_APOSTROPHES = str.maketrans("‘’", "''")


def normalize(text):
    """' I’m  Fine! ' -> "i'm fine": lower-case, no punctuation, single spaces."""
    cleaned = str(text or "").translate(CURLY_APOSTROPHES).casefold()
    return " ".join(NOT_WORD.sub(" ", cleaned).split())


def accepted_answers(item):
    answers = item.get("answers") or [item.get("answer", item.get("right"))]
    return {normalize(answer) for answer in answers}


def option_index(given):
    try:
        return int(given)
    except (TypeError, ValueError):
        return None


def check(item, given):
    """True if `given` answers the item (an option index or typed text)."""
    if "options" in item:
        return option_index(given) == item["answer"]
    return normalize(given) in accepted_answers(item)


def grade(items, answers):
    """{item_id: True/False} for every item, given {item_id: answer}."""
    return {item["id"]: check(item, answers.get(item["id"])) for item in items}


def passed(score, total, threshold=PASS_THRESHOLD):
    return total > 0 and score / total >= threshold
