import pytest

from src.lingua.app import create_app
from src.lingua.config.config import Config
from src.lingua.database import levels as levels_repository
from src.lingua.database import progress as progress_repository
from src.lingua.database import vision as vision_repository
from src.lingua.routes import auth
from src.lingua.tests.fakes import (
    FakeAccounts,
    FakeLevels,
    FakeProgress,
    FakeThread,
    FakeVision,
)
from src.lingua.vision.monitor import Monitor

TEST_CONFIG = {
    "TESTING": True,
    "SECRET_KEY": "test-secret-key-that-is-long-enough-123",
    "WTF_CSRF_ENABLED": False,
    "RATELIMIT_ENABLED": False,
    "DEVICE_ID": "test",
}
ACCOUNT_FUNCTIONS = ("account_exists", "create_account", "get_account", "get_account_by_id")
PROGRESS_FUNCTIONS = ("save_lesson_result", "lesson_results", "save_test_attempt", "unit_test_results")
VISION_FUNCTIONS = ("has_consent", "give_consent", "withdraw_consent", "start_session",
                    "end_session", "close_open_sessions", "save_baseline", "save_window")
LEVEL_FUNCTIONS = ("chosen_level", "save_level")


@pytest.fixture
def accounts(monkeypatch):
    fake = FakeAccounts()
    for name in ACCOUNT_FUNCTIONS:
        monkeypatch.setattr(auth, name, getattr(fake, name))
    return fake


@pytest.fixture
def progress(monkeypatch):
    fake = FakeProgress()
    for name in PROGRESS_FUNCTIONS:
        monkeypatch.setattr(progress_repository, name, getattr(fake, name))
    return fake


@pytest.fixture
def vision_store(monkeypatch):
    fake = FakeVision()
    for name in VISION_FUNCTIONS:
        monkeypatch.setattr(vision_repository, name, getattr(fake, name))
    return fake


@pytest.fixture
def levels(monkeypatch):
    fake = FakeLevels()
    for name in LEVEL_FUNCTIONS:
        monkeypatch.setattr(levels_repository, name, getattr(fake, name))
    return fake


@pytest.fixture
def content_dir():
    """The real course content; test modules can override this fixture."""
    return Config.CONTENT_DIR


@pytest.fixture
def app(tmp_path, accounts, progress, vision_store, levels, content_dir):
    flask_app = create_app(content_dir, overrides={**TEST_CONFIG, "DATA_DIR": tmp_path})
    flask_app.extensions["vision_monitor"] = Monitor(lambda app, account_id: FakeThread())
    return flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def new_learner_client(client, accounts):
    """Logged in for the first time: the level survey is not answered yet."""
    accounts.create_account("tester", "tester@example.com", "password123")
    client.post("/", data={"username": "tester", "password": "password123"})
    return client


@pytest.fixture
def logged_in_client(new_learner_client, accounts, levels):
    """A learner who already chose a level and rated sleepiness at this login."""
    levels.save_level(accounts.get_account("tester")["id"], "A2")
    with new_learner_client.session_transaction() as flask_session:
        flask_session["sleepiness_rated"] = True
    return new_learner_client
