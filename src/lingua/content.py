"""Course content: units with their lessons and test, loaded from JSON."""
from pathlib import Path

from flask import current_app

from src.lingua.course.loader import UnitLoader

UNITS_DIR = "units"


class ContentStore:
    def __init__(self, folder):
        loader = UnitLoader()
        self.units = loader.load_all(Path(folder) / UNITS_DIR)
        self.errors = loader.errors
        self.lessons = {ls["id"]: ls for unit in self.units for ls in unit["lessons"]}

    def all(self, kind):
        return [lesson for lesson in self.lessons.values() if lesson["type"] == kind]

    def get(self, kind, lesson_id):
        lesson = self.lessons.get(lesson_id)
        return lesson if lesson and lesson["type"] == kind else None

    def unit(self, unit_id):
        return next((unit for unit in self.units if unit["id"] == unit_id), None)


def store():
    return current_app.extensions["store"]
