import pytest

from src.lingua.app import create_app
from src.lingua.routes import auth
from src.lingua.tests.fakes import FakeAccounts

TEST_CONFIG = {
    "TESTING": True,
    "SECRET_KEY": "test-secret-key-that-is-long-enough-123",
    "WTF_CSRF_ENABLED": False,
    "RATELIMIT_ENABLED": False,
}
ACCOUNT_FUNCTIONS = ("account_exists", "create_account", "get_account", "get_account_by_id")


@pytest.fixture
def accounts(monkeypatch):
    fake = FakeAccounts()
    for name in ACCOUNT_FUNCTIONS:
        monkeypatch.setattr(auth, name, getattr(fake, name))
    return fake


@pytest.fixture
def app(tmp_path, accounts):
    return create_app(overrides={**TEST_CONFIG, "DATA_DIR": tmp_path})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def logged_in_client(client, accounts):
    accounts.create_account("tester", "tester@example.com", "password123")
    client.post("/", data={"username": "tester", "password": "password123"})
    return client
