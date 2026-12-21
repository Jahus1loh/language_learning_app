"""A simulated learner's behaviour, from its [[learners]] entry in simulation/conf.toml:
how fast and how well it answers, when it tires and pauses, what it does with breaks."""
import random

JITTER = (0.7, 1.3)  # an answer takes 70–130% of the learner's mean time


class Persona:
    def __init__(self, settings):
        self.settings = settings
        self.random = random.Random(settings["code"])  # the same choices on every run

    @property
    def code(self):
        return self.settings["code"]

    def tired(self, elapsed):
        start = self.settings["tired_after_seconds"]
        return 0 < start <= elapsed

    def answer_seconds(self, elapsed):
        slowdown = self.settings["tired_slowdown"] if self.tired(elapsed) else 1.0
        return self.settings["answer_seconds"] * slowdown * self.random.uniform(*JITTER)

    def answers_correctly(self, elapsed):
        accuracy = self.settings["tired_accuracy" if self.tired(elapsed) else "accuracy"]
        return self.random.random() < accuracy

    def pause_due(self, elapsed, taken):
        """The first pause that has started and was not taken yet, as (start, length)."""
        due = [tuple(pause) for pause in self.settings["pauses"] if pause[0] <= elapsed]
        return next((pause for pause in due if pause[0] not in taken), None)

    def accepts_breaks(self):
        return self.settings["breaks"] == "accept"

    def activity_counts(self, idle):
        """Mouse and keyboard counts for one activity summary (all zero while idle)."""
        if idle:
            return {"mouse_px": 0, "clicks": 0, "keys": 0}
        return {"mouse_px": self.random.randint(200, 1500), "clicks": self.random.randint(1, 5),
                "keys": self.random.randint(0, 20)}
