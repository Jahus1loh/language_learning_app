"""One fatigue level from the camera and behaviour scores."""
from src.lingua.config.settings import section
from src.lingua.fatigue.scoring import weighted_mean

LEVELS = ("low", "medium", "high")


def level_settings():
    return section("fatigue")["levels"]


def fused_score(camera, behaviour):
    """Weighted mean of the scores that exist; None when both are missing."""
    weights = section("fatigue")["fusion"]["weights"]
    return weighted_mean({"camera": camera, "behaviour": behaviour}, weights)


def level_of(score):
    """'low', 'medium' or 'high' by the conf.toml thresholds; None without a score."""
    if score is None:
        return None
    limits = level_settings()
    if score >= limits["high"]:
        return "high"
    return "medium" if score >= limits["medium"] else "low"


class LevelHold:
    """Shows a new level only after it kept coming out for `hold_seconds`,
    so a score close to a threshold does not make the level flicker."""

    def __init__(self):
        self.shown = self.candidate = self.candidate_since = None
        self.hold_seconds = level_settings()["hold_seconds"]

    def check(self, level, now):
        """Record the level that came out at `now` and return the level to show."""
        self._track(level, now)
        if self.shown is None or now - self.candidate_since >= self.hold_seconds:
            self.shown = level
        return self.shown

    def _track(self, level, now):
        if level != self.candidate:
            self.candidate, self.candidate_since = level, now
