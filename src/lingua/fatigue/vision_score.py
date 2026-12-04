"""Camera fatigue score: how far the learner's measures moved from their
session baseline towards tiredness, as one number from 0 (fresh) to 1 (tired)."""
from src.lingua.config.settings import section


def vision_settings():
    return section("fatigue")["vision"]


def clamp(value):
    return min(max(value, 0.0), 1.0)


def metric_score(live, base, full_change):
    """0 at the baseline, 1 once the measure moved `full_change` towards fatigue."""
    return clamp((live - base) / full_change)


def weighted_mean(scores, weights):
    total_weight = sum(weights[name] for name in scores)
    return sum(scores[name] * weights[name] for name in scores) / total_weight


def vision_score(means, baseline):
    """0-1 fatigue of one window, or None before calibration or without a face."""
    if not means or not baseline:
        return None
    settings = vision_settings()
    scores = {name: metric_score(means[name], baseline[name], change)
              for name, change in settings["full_change"].items()}
    return weighted_mean(scores, settings["weights"])
