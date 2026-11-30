import pytest

from src.lingua.config.settings import section
from src.lingua.vision.calibration import Calibration
from src.lingua.vision.window import WindowAverage

MIN_YAWN = section("vision")["extractor"]["min_yawn_duration"]
CALIBRATION_SECONDS = section("vision")["calibration_seconds"]
MIN_FRAMES = section("vision")["calibration_min_frames"]


def features(ear=0.3, yawn_ended=False, yawn_seconds=0.0):
    return {"EAR": ear, "MAR": 0.1, "BLINKS_PER_MINUTE": 15, "PERCLOS": 5.0,
            "YAWNS_PER_MINUTE": 0, "YAWN_ENDED": yawn_ended, "YAWN_DURATION_SECONDS": yawn_seconds}


def test_window_averages_face_frames():
    window = WindowAverage(started_at=0)
    window.add(features(ear=0.2))
    window.add(features(ear=0.4))
    assert window.means()["ear"] == pytest.approx(0.3)


def test_window_without_face_has_no_means():
    window = WindowAverage(started_at=0)
    window.add(None)
    assert window.means() is None
    assert window.face_coverage() == 0.0


def test_missed_frames_lower_face_coverage():
    window = WindowAverage(started_at=0)
    for frame in (features(), features(), features(), None):
        window.add(frame)
    assert window.summary(now=60)["face_coverage"] == 0.75


def test_only_long_yawns_are_counted():
    window = WindowAverage(started_at=0)
    window.add(features(yawn_ended=True, yawn_seconds=MIN_YAWN / 2))
    window.add(features(yawn_ended=True, yawn_seconds=MIN_YAWN + 0.5))
    assert window.yawns == 1


def feed(calibration, frames, now):
    for _ in range(frames):
        calibration.add(features(), now)


def test_calibration_waits_for_the_full_time():
    calibration = Calibration(started_at=0)
    feed(calibration, MIN_FRAMES, now=CALIBRATION_SECONDS - 1)
    assert not calibration.done
    assert calibration.seconds_left(CALIBRATION_SECONDS - 1) == 1


def test_calibration_needs_enough_face_frames():
    calibration = Calibration(started_at=0)
    feed(calibration, MIN_FRAMES - 1, now=CALIBRATION_SECONDS)
    assert not calibration.done


def test_calibration_sets_baseline_when_due():
    calibration = Calibration(started_at=0)
    feed(calibration, MIN_FRAMES, now=CALIBRATION_SECONDS)
    assert calibration.baseline["ear"] == pytest.approx(0.3)
