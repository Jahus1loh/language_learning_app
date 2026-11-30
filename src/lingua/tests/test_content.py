from src.lingua.content import ContentStore
from src.lingua.tests.builders import gap_test, vocab_lesson, write_unit

VOCAB = vocab_lesson("v1")
TEST = gap_test("t1")


def test_loads_unit_with_lessons_and_test(tmp_path):
    write_unit(tmp_path, "u1", 1, {"words.json": VOCAB, "test.json": TEST})
    store = ContentStore(tmp_path)
    assert store.unit("u1")["lessons"][0]["unit"] == "u1"
    assert store.unit("u1")["test"]["id"] == "t1"
    assert store.get("vocabulary", "v1") and not store.errors


def test_units_are_sorted_by_order(tmp_path):
    write_unit(tmp_path, "b", 1, {})
    write_unit(tmp_path, "a", 2, {})
    assert [unit["id"] for unit in ContentStore(tmp_path).units] == ["b", "a"]


def test_broken_lesson_is_skipped_and_reported(tmp_path):
    write_unit(tmp_path, "u1", 1, {"words.json": {**VOCAB, "cards": []}})
    store = ContentStore(tmp_path)
    assert store.unit("u1")["lessons"] == []
    assert "'cards' is empty" in store.errors[0]


def test_duplicate_lesson_id_is_rejected(tmp_path):
    write_unit(tmp_path, "u1", 1, {"a.json": VOCAB, "b.json": VOCAB})
    store = ContentStore(tmp_path)
    assert len(store.unit("u1")["lessons"]) == 1
    assert "used twice" in store.errors[0]


def test_unknown_question_kind_is_rejected(tmp_path):
    bad_test = {**TEST, "questions": [{"id": "q1", "kind": "essay"}]}
    write_unit(tmp_path, "u1", 1, {"test.json": bad_test})
    assert "unknown kind 'essay'" in ContentStore(tmp_path).errors[0]
