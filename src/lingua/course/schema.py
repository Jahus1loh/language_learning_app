"""Required keys for every kind of content file."""


class ContentError(ValueError):
    """A content file does not match the expected structure."""


UNIT_KEYS = {"id", "title", "level", "order"}
LESSON_KEYS = {"type", "id", "title", "order"}
TEST_KEYS = {"type", "id", "title", "questions"}

# lesson type -> (name of the item list, keys every item must have)
SCHEMA = {
    "vocabulary": ("cards", {"id", "front", "back"}),
    "reading": ("questions", {"id", "prompt", "options", "answer"}),
    "grammar": ("items", {"id", "sentence", "answer"}),
    "quiz": ("questions", {"id", "prompt", "options", "answer"}),
    "matching": ("pairs", {"id", "left", "right"}),
    "ordering": ("items", {"id", "words", "answer"}),
    "translation": ("items", {"id", "source", "answers"}),
}

# test question kind -> keys that kind needs
QUESTION_KEYS = {
    "choice": {"id", "kind", "prompt", "options", "answer"},
    "gap": {"id", "kind", "sentence", "answer"},
    "order": {"id", "kind", "words", "answer"},
    "translate": {"id", "kind", "source", "answers"},
}


def require_keys(data, keys, label):
    missing = keys - data.keys()
    if missing:
        raise ContentError(f"{label} lacks {sorted(missing)}")


def require_items(data, field):
    if not data.get(field):
        raise ContentError(f"'{field}' is empty")
    return data[field]


def validate_unit(unit):
    require_keys(unit, UNIT_KEYS, "unit")


def validate_lesson(lesson):
    require_keys(lesson, LESSON_KEYS, "lesson")
    if lesson["type"] not in SCHEMA:
        raise ContentError(f"unknown type '{lesson['type']}'")
    field, keys = SCHEMA[lesson["type"]]
    for item in require_items(lesson, field):
        require_keys(item, keys, f"item {item.get('id', '?')}")


def validate_test(test):
    require_keys(test, TEST_KEYS, "test")
    for question in require_items(test, "questions"):
        kind = question.get("kind")
        if kind not in QUESTION_KEYS:
            raise ContentError(f"question {question.get('id', '?')} has unknown kind '{kind}'")
        require_keys(question, QUESTION_KEYS[kind], f"question {question['id']}")
