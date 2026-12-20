from src.lingua.config.settings import section
from src.lingua.fatigue.level_log import LevelLog

INTERVAL = section("fatigue")["log"]["sample_seconds"]
UNKNOWN = {"level": None, "score": None, "camera": None, "behaviour": None}


def status(level, score=0.5):
    return {"level": level, "score": score, "camera": None, "behaviour": score}


def kinds(lines):
    return [kind for kind, _ in lines]


def test_nothing_is_logged_before_anything_is_known():
    assert LevelLog().lines(UNKNOWN, now=0) == []


def test_first_level_is_a_change_and_a_sample():
    lines = LevelLog().lines(status("low", 0.1), now=0)
    assert lines == [("fatigue_level_changed", {"from": None, "to": "low"}),
                     ("fatigue_sample", status("low", 0.1))]


def test_samples_come_once_per_interval():
    log = LevelLog()
    log.lines(status("low"), now=0)
    assert log.lines(status("low"), now=INTERVAL - 1) == []
    assert kinds(log.lines(status("low"), now=INTERVAL)) == ["fatigue_sample"]


def test_level_change_is_logged_at_once():
    log = LevelLog()
    log.lines(status("low"), now=0)
    assert log.lines(status("high"), now=5) == [
        ("fatigue_level_changed", {"from": "low", "to": "high"})]
