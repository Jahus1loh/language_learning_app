import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

from src.lingua.config.settings import section

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

APP, DB, SECURITY, STUDY = section("app"), section("db"), section("security"), section("study")


def env_or(key, default):
    """An .env value wins over the conf.toml default."""
    return os.environ.get(key) or default


def data_dir(root):
    """DATA_DIR from .env (relative to the project root) wins over [app] data_dir, so the
    simulated dry run can keep its events apart from real ones."""
    project_root = root.parents[1]
    return project_root / os.environ["DATA_DIR"] if os.environ.get("DATA_DIR") else root / APP["data_dir"]


def db_config():
    return {
        "host": env_or("DB_HOST", DB["host"]),
        "port": int(env_or("DB_PORT", DB["port"])),
        "user": env_or("DB_USER", DB["user"]),
        "password": os.environ.get("DB_PASSWORD", ""),
        "database": env_or("DB_NAME", DB["name"]),
        "autocommit": True,
    }


class Config:
    ROOT = Path(__file__).resolve().parents[1]
    CONTENT_DIR = ROOT / APP["content_dir"]
    DATA_DIR = data_dir(ROOT)

    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=APP["session_lifetime_minutes"])
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = APP["secure_cookies"]
    WTF_CSRF_TIME_LIMIT = None

    DB_CONFIG = db_config()
    PASSWORD_HASH_METHOD = SECURITY["password_hash_method"]
    LOGIN_RATE_LIMIT = SECURITY["login_rate_limit"]
    DEVICE_ID = env_or("DEVICE_ID", STUDY["device_id"])
