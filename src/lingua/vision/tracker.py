"""Turns the stream of per-frame features into a baseline, minute rows and a live snapshot.
There is no camera here, so it can be tested with made-up features."""
from src.lingua.config.settings import section
from src.lingua.vision.calibration import Calibration
from src.lingua.vision.window import METRICS, WindowAverage


def live_values(features):
    return {name: round(float(features[key]), 3) for name, key in METRICS.items()}


class SessionTracker:
    """`store` receives save_baseline(baseline) and save_window(summary) calls."""

    def __init__(self, started_at, store):
        self.calibration = Calibration(started_at)
        self.window = WindowAverage(started_at)
        self.interval = section("vision")["summary_interval_seconds"]
        self.store = store
        self.features = None
        self.last_means = None

    def process(self, features, now):
        """Take one frame's features (None when no face was found)."""
        self.features = features
        self._calibrate(features, now)
        self.window.add(features)
        if self.window.elapsed(now) >= self.interval:
            self.flush(now)

    def _calibrate(self, features, now):
        if self.calibration.done:
            return
        self.calibration.add(features, now)
        if self.calibration.done:
            self.store.save_baseline(self.calibration.baseline)

    def flush(self, now):
        """Save the current window (if it saw any frame) and start a new one."""
        if self.window.face_frames + self.window.missed_frames:
            self.store.save_window(self.window.summary(now))
            self.last_means = self.window.means()
        self.window = WindowAverage(now)

    def state(self):
        if self.features is None:
            return "no_face"
        return "tracking" if self.calibration.done else "calibrating"

    def snapshot(self, now):
        """What the live indicator shows."""
        live = live_values(self.features) if self.features else None
        return {"state": self.state(), "seconds_left": self.calibration.seconds_left(now),
                "live": live, "baseline": self.calibration.baseline}

    def last_minute(self):
        """(means of the last finished minute, baseline) for the fatigue score."""
        return self.last_means, self.calibration.baseline
