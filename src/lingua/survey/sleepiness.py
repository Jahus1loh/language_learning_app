"""Karolinska Sleepiness Scale (KSS): the learner rates sleepiness 1-9 at every login."""
from src.lingua.config.settings import section

SCALE = range(1, 10)


def kss_options():
    """One {value, label} per step; only the odd steps have a label (standard KSS)."""
    labels = section("survey")["sleepiness_labels"]
    return [{"value": step, "label": labels.get(str(step), "")} for step in SCALE]


def read_rating(answer):
    """The rating as an int 1-9, or None if the answer is not one of the steps."""
    return int(answer) if answer in {str(step) for step in SCALE} else None
