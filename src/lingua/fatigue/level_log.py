"""Which fatigue lines to write to events.jsonl: a fatigue_sample every sample_seconds
(once anything is known) and fatigue_level_changed whenever the shown level changes.
It only decides; the route writes the lines."""
from src.lingua.config.settings import section

SAMPLE_KEYS = ("level", "score", "camera", "behaviour")


class LevelLog:
    def __init__(self):
        self.level = self.sampled_at = None

    def lines(self, status, now):
        """[(kind, data), ...] to log for this status."""
        return self._level_change(status) + self._sample(status, now)

    def _level_change(self, status):
        if status["level"] == self.level:
            return []
        change = {"from": self.level, "to": status["level"]}
        self.level = status["level"]
        return [("fatigue_level_changed", change)]

    def _sample(self, status, now):
        if status["score"] is None or not self._sample_due(now):
            return []
        self.sampled_at = now
        return [("fatigue_sample", {key: status[key] for key in SAMPLE_KEYS})]

    def _sample_due(self, now):
        interval = section("fatigue")["log"]["sample_seconds"]
        return self.sampled_at is None or now - self.sampled_at >= interval
