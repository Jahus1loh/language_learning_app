import pytest

from src.lingua.config.settings import section
from src.lingua.fatigue.learner_state import LearnerState
from src.lingua.fatigue.status import camera_score, fatigue_status
from src.lingua.tests.fakes import FakeThread
from src.lingua.vision.monitor import Monitor

LIMITS = section("fatigue")["levels"]
FULL_CHANGE = section("fatigue")["vision"]["full_change"]
BASELINE = {"ear": 0.3, "mar": 0.1, "blinks_per_minute": 15.0, "perclos": 5.0,
            "yawns_per_minute": 0.0}
TIRED = {name: BASELINE[name] + FULL_CHANGE.get(name, 0.0) for name in BASELINE}


def running_monitor(minute):
    thread = FakeThread()
    thread.minute = minute
    monitor = Monitor(lambda app, account_id: thread)
    monitor.start(app=None, account_id=1)
    return monitor


def test_no_camera_score_when_the_camera_is_off():
    assert camera_score(Monitor(lambda app, account_id: FakeThread()), account_id=1) is None


def test_camera_score_comes_from_the_last_minute():
    assert camera_score(running_monitor((TIRED, BASELINE)), account_id=1) == pytest.approx(1.0)


def test_other_learners_camera_is_not_used():
    assert camera_score(running_monitor((TIRED, BASELINE)), account_id=2) is None


def test_no_level_before_anything_is_known():
    status = fatigue_status(LearnerState(), camera=None, now=0)
    assert status["level"] is None and status["score"] is None


def test_tired_camera_alone_gives_high_level():
    assert fatigue_status(LearnerState(), camera=1.0, now=0)["level"] == "high"


def test_level_is_held_between_polls():
    state = LearnerState()
    fatigue_status(state, camera=0.0, now=0)
    assert fatigue_status(state, camera=1.0, now=1)["level"] == "low"
    assert fatigue_status(state, camera=1.0, now=1 + LIMITS["hold_seconds"])["level"] == "high"
