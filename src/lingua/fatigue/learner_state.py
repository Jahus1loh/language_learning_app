"""What stage E3 keeps in memory about each learner's current login: the events for
the behavioural score and the held fatigue level. events.jsonl stays the permanent log;
this state is emptied at login and logout."""
import threading

from flask import current_app

from src.lingua.fatigue.assessment import LevelHold
from src.lingua.fatigue.interventions import InterventionHistory, next_intervention
from src.lingua.fatigue.level_log import LevelLog


class LearnerState:
    def __init__(self):
        self.lock = threading.Lock()
        self.events = []
        self.hold = LevelHold()
        self.interventions = InterventionHistory()
        self.level_log = LevelLog()

    def add_event(self, event):
        with self.lock:
            self.events.append(event)

    def event_list(self):
        with self.lock:
            return list(self.events)

    def held_level(self, level, now):
        with self.lock:
            return self.hold.check(level, now)

    def suggested_intervention(self, level, now):
        with self.lock:
            return next_intervention(level, self.interventions, self.events, now)

    def intervention_shown(self, kind, level, now):
        with self.lock:
            self.interventions.record_shown(kind, level, now)

    def log_lines(self, status, now):
        with self.lock:
            return self.level_log.lines(status, now)


class LearnerStates:
    def __init__(self):
        self.lock = threading.Lock()
        self.by_account = {}

    def of(self, account_id):
        with self.lock:
            return self.by_account.setdefault(account_id, LearnerState())

    def forget(self, account_id):
        with self.lock:
            self.by_account.pop(account_id, None)


def init_learner_states(app):
    app.extensions["fatigue_learners"] = LearnerStates()


def learner_states():
    return current_app.extensions["fatigue_learners"]
