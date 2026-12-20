"""Helpers that write small course folders for tests."""
import json


def vocab_lesson(lesson_id, order=1):
    return {"type": "vocabulary", "id": lesson_id, "title": f"Words {lesson_id}", "order": order,
            "cards": [{"id": "c1", "front": "dog", "back": "pies"}]}


def gap_test(test_id):
    return {"type": "test", "id": test_id, "title": "Test",
            "questions": [{"id": "q1", "kind": "gap", "sentence": "I ___ tea.", "answer": "drink"}]}


def write_unit(root, folder, order, files, level="A2"):
    unit_dir = root / "units" / folder
    unit_dir.mkdir(parents=True)
    unit = {"id": folder, "title": folder, "level": level, "order": order}
    for name, data in {"unit.json": unit, **files}.items():
        (unit_dir / name).write_text(json.dumps(data), encoding="utf-8")
