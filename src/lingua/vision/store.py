"""Saves one camera session's rows. The camera thread is outside any request,
so every write opens its own app context (and so its own DB connection)."""
from src.lingua.database import vision as vision_db


class SessionStore:
    def __init__(self, app, session_id):
        self.app = app
        self.session_id = session_id

    def save_baseline(self, baseline):
        with self.app.app_context():
            vision_db.save_baseline(self.session_id, baseline)

    def save_window(self, summary):
        with self.app.app_context():
            vision_db.save_window(self.session_id, summary)

    def end(self):
        with self.app.app_context():
            vision_db.end_session(self.session_id)
