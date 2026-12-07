import re

import pytest

from src.lingua.fatigue.content import exercises, exercises_for, videos

YOUTUBE_ID = re.compile(r"[A-Za-z0-9_-]{11}")


@pytest.mark.parametrize("intervention", ["micro_exercise", "workout"])
def test_every_exercise_kind_has_content(intervention):
    assert exercises_for(intervention)


@pytest.mark.parametrize("exercise", exercises(), ids=lambda exercise: exercise["id"])
def test_exercise_steps_have_text_and_time(exercise):
    assert exercise["title"] and exercise["steps"]
    assert all(step["text"] and step["seconds"] > 0 for step in exercise["steps"])


def test_exercise_ids_are_unique():
    ids = [exercise["id"] for exercise in exercises()]
    assert len(ids) == len(set(ids))


def test_videos_are_youtube_ids():
    assert videos() and all(YOUTUBE_ID.fullmatch(video["id"]) for video in videos())
