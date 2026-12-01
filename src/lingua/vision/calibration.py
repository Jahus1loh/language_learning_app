"""Per-session baseline (report 4.1): observe the learner first, judge later."""
from src.lingua.config.settings import section
from src.lingua.vision.window import WindowAverage


class Calibration:
    """Collects frames until both the time and the face-frame minimum are reached."""

    def __init__(self, started_at):
        self.window = WindowAverage(started_at)
        self.seconds = section("vision")["calibration_seconds"]
        self.min_frames = section("vision")["calibration_min_frames"]
        self.baseline = None

    @property
    def done(self):
        return self.baseline is not None

    def add(self, features, now):
        if self.done:
            return
        self.window.add(features)
        if self._is_due(now):
            self.baseline = self.window.means()

    def _is_due(self, now):
        long_enough = self.window.elapsed(now) >= self.seconds
        return long_enough and self.window.face_frames >= self.min_frames

    def seconds_left(self, now):
        return max(0, round(self.seconds - self.window.elapsed(now)))
