"""This session's events per learner, kept in memory for the behavioural scorer.
events.jsonl stays the permanent log; the buffer is emptied at login and logout."""
import threading

from flask import current_app


class EventBuffer:
    def __init__(self):
        self.lock = threading.Lock()
        self.by_account = {}

    def add(self, account_id, event):
        with self.lock:
            self.by_account.setdefault(account_id, []).append(event)

    def events(self, account_id):
        with self.lock:
            return list(self.by_account.get(account_id, ()))

    def clear(self, account_id):
        with self.lock:
            self.by_account.pop(account_id, None)


def init_event_buffer(app):
    app.extensions["fatigue_events"] = EventBuffer()


def event_buffer():
    return current_app.extensions["fatigue_events"]
