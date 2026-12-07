"""Intervention content: exercises (steps with seconds) and funny videos (YouTube ids),
read from JSON files so they can be changed without touching the code."""
import json
from functools import cache
from pathlib import Path

from src.lingua.config.settings import section

APP_ROOT = Path(__file__).resolve().parents[1]


def interventions_dir():
    folder = section("fatigue")["interventions"]["content_folder"]
    return APP_ROOT / section("app")["content_dir"] / folder


def read_json(name):
    with (interventions_dir() / name).open(encoding="utf-8") as json_file:
        return json.load(json_file)


@cache
def exercises():
    return read_json("exercises.json")["exercises"]


@cache
def videos():
    return read_json("videos.json")["videos"]


def exercises_for(intervention):
    """The exercises of one kind, e.g. 'micro_exercise' or 'workout'."""
    return [exercise for exercise in exercises() if exercise["intervention"] == intervention]
