import pytest

from src.lingua.config.settings import section
from src.lingua.tests.test_vision_window import features
from src.lingua.vision.tracker import SessionTracker

VISION = section("vision")
INTERVAL = VISION["summary_interval_seconds"]


class RecordingStore:
    def __init__(self):
        self.baselines, self.windows = [], []

    def save_baseline(self, baseline):
        self.baselines.append(baseline)

    def save_window(self, summary):
        self.windows.append(summary)


def run(tracker, frames, seconds):
    for index in range(frames):
        tracker.process(features(), now=seconds * (index + 1) / frames)


def test_starts_without_a_face():
    assert SessionTracker(0, RecordingStore()).snapshot(0)["state"] == "no_face"


def test_is_calibrating_before_the_baseline():
    tracker = SessionTracker(0, RecordingStore())
    tracker.process(features(), now=1)
    assert tracker.snapshot(1)["state"] == "calibrating"


def test_saves_baseline_once_and_then_tracks():
    store = RecordingStore()
    tracker = SessionTracker(0, store)
    run(tracker, VISION["calibration_min_frames"] * 2, VISION["calibration_seconds"] + 1)
    assert len(store.baselines) == 1
    assert tracker.snapshot(0)["state"] == "tracking"


def test_saves_one_row_per_interval():
    store = RecordingStore()
    run(SessionTracker(0, store), 100, INTERVAL * 2)
    assert len(store.windows) == 2


def test_flush_saves_the_partial_window_only_if_it_has_frames():
    store = RecordingStore()
    tracker = SessionTracker(0, store)
    tracker.flush(now=5)
    tracker.process(None, now=6)
    tracker.flush(now=7)
    assert [row["frames"] for row in store.windows] == [0]


def test_no_last_minute_before_the_first_window_ends():
    tracker = SessionTracker(0, RecordingStore())
    tracker.process(features(), now=1)
    assert tracker.last_minute()[0] is None


def test_finished_minute_is_kept_for_the_fatigue_score():
    tracker = SessionTracker(0, RecordingStore())
    run(tracker, frames=10, seconds=INTERVAL)
    means, _ = tracker.last_minute()
    assert means["ear"] == pytest.approx(features()["EAR"])
