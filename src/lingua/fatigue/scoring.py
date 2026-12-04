"""Small helpers shared by the fatigue scorers."""


def clamp(value):
    return min(max(value, 0.0), 1.0)


def weighted_mean(scores, weights):
    """Weighted mean of the scores that are not None; None if all are missing."""
    known = {name: score for name, score in scores.items() if score is not None}
    if not known:
        return None
    total_weight = sum(weights[name] for name in known)
    return sum(score * weights[name] for name, score in known.items()) / total_weight
