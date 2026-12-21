"""The answer timers restart after a break or a "Still there?" pause, so that pause is not
counted as slow answering (dry-run finding). The scripts agree on one event name."""
import pytest

from src.lingua.config.config import Config

STATIC = Config.ROOT / "static"
RESUMED = '"learning:resumed"'


def script(name):
    return (STATIC / name).read_text(encoding="utf-8")


@pytest.mark.parametrize("name", ["interventions.js", "inactivity.js"])
def test_closing_a_break_or_coming_back_resumes_learning(name):
    assert f"new CustomEvent({RESUMED})" in script(name)


@pytest.mark.parametrize("name", ["item-timer.js", "flashcards.js"])
def test_answer_timers_restart_when_learning_resumes(name):
    assert f"addEventListener({RESUMED}" in script(name)
