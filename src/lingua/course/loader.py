"""Reads unit folders (unit.json + lesson files + test.json) from disk.

A broken file is skipped and reported in `errors`, so one typo in a
colleague's JSON never takes the whole app down.
"""
import json
import logging
from operator import itemgetter

from src.lingua.course.schema import (
    ContentError,
    validate_lesson,
    validate_test,
    validate_unit,
)

log = logging.getLogger(__name__)

UNIT_FILE, TEST_FILE = "unit.json", "test.json"
SPECIAL_FILES = {UNIT_FILE, TEST_FILE}
READ_ERRORS = (ValueError, AttributeError, TypeError)  # bad JSON or wrong structure


class UnitLoader:
    def __init__(self):
        self.errors, self.seen_ids = [], set()

    def load_all(self, units_dir):
        folders = sorted(p for p in units_dir.iterdir() if p.is_dir())
        units = [unit for unit in map(self.load, folders) if unit]
        return sorted(units, key=itemgetter("order"))

    def load(self, unit_dir):
        unit = self._read(unit_dir / UNIT_FILE, validate_unit)
        if unit:
            unit["lessons"] = self._lessons(unit_dir, unit["id"])
            unit["test"] = self._test(unit_dir, unit["id"])
        return unit

    def _lessons(self, unit_dir, unit_id):
        paths = [p for p in sorted(unit_dir.glob("*.json")) if p.name not in SPECIAL_FILES]
        lessons = [self._read(path, validate_lesson) for path in paths]
        return sorted((tag(ls, unit_id) for ls in lessons if ls), key=itemgetter("order"))

    def _test(self, unit_dir, unit_id):
        path = unit_dir / TEST_FILE
        test = path.exists() and self._read(path, validate_test)
        return tag(test, unit_id) if test else None

    def _read(self, path, validate):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            validate(data)
            self._claim_id(data["id"])
            return data
        except READ_ERRORS as error:
            self._fail(path, error)

    def _claim_id(self, content_id):
        if content_id in self.seen_ids:
            raise ContentError(f"id '{content_id}' is used twice")
        self.seen_ids.add(content_id)

    def _fail(self, path, error):
        self.errors.append(f"{path.parent.name}/{path.name}: {error}")
        log.warning("Skipped %s: %s", path, error)


def tag(content, unit_id):
    content["unit"] = unit_id
    return content
