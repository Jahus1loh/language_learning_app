"""Averages the live features over a time window: one stored row per summary interval,
and the learner's baseline during calibration."""
from src.lingua.config.settings import section

METRICS = {
    "ear": "EAR",
    "mar": "MAR",
    "blinks_per_minute": "BLINKS_PER_MINUTE",
    "perclos": "PERCLOS",
    "yawns_per_minute": "YAWNS_PER_MINUTE",
}


def is_completed_yawn(features):
    """True on the frame where a long enough yawn ends (a short mouth opening is not one)."""
    min_duration = section("vision")["extractor"]["min_yawn_duration"]
    return features["YAWN_ENDED"] and features["YAWN_DURATION_SECONDS"] >= min_duration


class WindowAverage:
    """Running means of METRICS since `started_at`; frames without a face are counted apart."""

    def __init__(self, started_at):
        self.started_at = started_at
        self.face_frames = self.missed_frames = self.yawns = 0
        self.totals = dict.fromkeys(METRICS, 0.0)

    def add(self, features):
        """Add one frame's features, or None when no face was found."""
        if features is None:
            self.missed_frames += 1
            return
        self._add_face(features)

    def _add_face(self, features):
        self.face_frames += 1
        self.yawns += is_completed_yawn(features)
        for name, key in METRICS.items():
            self.totals[name] += float(features[key])

    def elapsed(self, now):
        return now - self.started_at

    def means(self):
        """{metric: mean}, or None if no face was seen in the window."""
        if not self.face_frames:
            return None
        return {name: total / self.face_frames for name, total in self.totals.items()}

    def face_coverage(self):
        """Share of frames (0-1) in which a face was tracked."""
        frames = self.face_frames + self.missed_frames
        return self.face_frames / frames if frames else 0.0

    def summary(self, now):
        """The window as one row for the vision_metrics table."""
        return {"window_seconds": round(self.elapsed(now), 1), "frames": self.face_frames,
                "face_coverage": round(self.face_coverage(), 3), "yawns": self.yawns,
                "means": self.means()}
