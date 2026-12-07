"""Which intervention (przerywnik) the learner should get now. Fatigue interventions
follow the level with a cooldown. The welcome-back card is due once away_seconds passed
since the last answer or the end of one of our interventions; closing the card is
presence too, so it ends the absence and the card is not shown twice."""
from src.lingua.config.settings import section
from src.lingua.fatigue.assessment import LEVELS

PRESENCE_KINDS = ("card_answered", "item_answered", "lesson_completed", "test_submitted",
                  "intervention_finished", "intervention_dismissed")
WELCOME_BACK = "welcome_back"
BREAK_MENU = "break_menu"


def intervention_settings():
    return section("fatigue")["interventions"]


def away_seconds():
    return section("fatigue")["behaviour"]["away_seconds"]


def was_away(events, now):
    """True if the learner's last answer or finished intervention is away_seconds old."""
    times = [event["t"] for event in events if event["kind"] in PRESENCE_KINDS]
    return bool(times) and now - times[-1] >= away_seconds()


class InterventionHistory:
    """When and at which level the last fatigue intervention was shown (the cooldown)."""

    def __init__(self):
        self.shown_at = self.shown_level = None

    def is_cooling_down(self, now):
        cooldown = intervention_settings()["cooldown_seconds"]
        return self.shown_at is not None and now - self.shown_at < cooldown

    def allows(self, level, now):
        """Outside the cooldown, or the level is higher than at the last intervention."""
        if not self.is_cooling_down(now):
            return True
        return LEVELS.index(level) > LEVELS.index(self.shown_level)

    def record_shown(self, kind, level, now):
        """Start the cooldown; the welcome-back card does not start one."""
        if kind != WELCOME_BACK:
            self.shown_at, self.shown_level = now, level


def next_intervention(level, history, events, now):
    """welcome_back first, then the level's intervention unless cooling down; else None."""
    if was_away(events, now):
        return WELCOME_BACK
    kind = intervention_settings()["by_level"].get(level)
    return kind if kind and history.allows(level, now) else None
