"""In-memory stand-ins for the MySQL repositories, so tests need no DB."""
from datetime import datetime

from werkzeug.security import generate_password_hash

from src.lingua.database.accounts import AccountExistsError


class FakeAccounts:
    def __init__(self):
        self.rows = {}

    def account_exists(self, username, email):
        return any(row["username"] == username or row["email"] == email
                   for row in self.rows.values())

    def create_account(self, username, email, password):
        if self.account_exists(username, email):
            raise AccountExistsError
        account_id = len(self.rows) + 1
        self.rows[account_id] = self._row(account_id, username, email, password)

    def _row(self, account_id, username, email, password):
        hashed = generate_password_hash(password)
        return {"id": account_id, "username": username, "email": email,
                "password": hashed, "registered": datetime(2026, 11, 28)}

    def get_account(self, username):
        return next((r for r in self.rows.values() if r["username"] == username), None)

    def get_account_by_id(self, account_id):
        return self.rows.get(account_id)


class FakeProgress:
    def __init__(self):
        self.lessons, self.attempts = {}, []

    def save_lesson_result(self, account_id, lesson_id, score, total):
        old = self.lessons.get((account_id, lesson_id), {"best_score": 0})
        best = max(old["best_score"], score)
        self.lessons[(account_id, lesson_id)] = {"best_score": best, "total": total}

    def lesson_results(self, account_id):
        return {lesson: row for (owner, lesson), row in self.lessons.items()
                if owner == account_id}

    def save_test_attempt(self, account_id, unit_id, score, total, passed):
        self.attempts.append((account_id, unit_id, score, total, passed))

    def unit_test_results(self, account_id):
        results = {}
        for owner, unit_id, score, total, passed in self.attempts:
            if owner == account_id:
                results[unit_id] = _merge(results.get(unit_id), score, total, passed)
        return results


def _merge(result, score, total, passed):
    result = result or {"passed": False, "best_score": 0, "total": total, "attempts": 0}
    return {"passed": result["passed"] or passed, "best_score": max(result["best_score"], score),
            "total": total, "attempts": result["attempts"] + 1}


class FakeLevels:
    def __init__(self):
        self.levels = {}

    def chosen_level(self, account_id):
        return self.levels.get(account_id)

    def save_level(self, account_id, level):
        self.levels[account_id] = level


class FakeVision:
    def __init__(self):
        self.consents, self.sessions, self.windows = set(), {}, []

    def has_consent(self, account_id):
        return account_id in self.consents

    def give_consent(self, account_id):
        self.consents.add(account_id)

    def withdraw_consent(self, account_id):
        self.consents.discard(account_id)
        self.sessions = {sid: s for sid, s in self.sessions.items() if s["account_id"] != account_id}

    def start_session(self, account_id):
        session_id = len(self.sessions) + 1
        self.sessions[session_id] = {"account_id": account_id, "ended": False, "baseline": None}
        return session_id

    def end_session(self, session_id):
        self.sessions[session_id]["ended"] = True

    def close_open_sessions(self):
        open_ids = [sid for sid, s in self.sessions.items() if not s["ended"]]
        for session_id in open_ids:
            self.end_session(session_id)
        return len(open_ids)

    def save_baseline(self, session_id, baseline):
        self.sessions[session_id]["baseline"] = baseline

    def save_window(self, session_id, summary):
        self.windows.append((session_id, summary))


class FakeThread:
    def __init__(self):
        self.alive, self.touched = True, 0
        self.minute = (None, None)

    def is_alive(self):
        return self.alive

    def stop(self):
        self.alive = False

    def join(self, timeout):
        pass

    def touch(self):
        self.touched += 1

    def snapshot(self):
        return {"state": "calibrating"}

    def last_minute(self):
        return self.minute
