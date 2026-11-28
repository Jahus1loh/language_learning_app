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
