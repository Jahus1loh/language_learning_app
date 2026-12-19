from flask import Flask

from src.lingua import events, modules
from src.lingua.config.config import Config
from src.lingua.content import ContentStore
from src.lingua.course.access import init_access
from src.lingua.database.db import init_db
from src.lingua.extensions import init_extensions
from src.lingua.fatigue.learner_state import init_learner_states
from src.lingua.routes import (
    auth,
    errors,
    fatigue,
    main,
    sleepiness,
    survey,
    unit_test,
    vision,
)
from src.lingua.security import init_security


def create_app(content_dir=None, overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    validate_config(app)
    init_services(app)
    app.extensions["store"] = ContentStore(content_dir or Config.CONTENT_DIR)
    register_blueprints(app)
    return app


def validate_config(app):
    secret_key = app.config["SECRET_KEY"]
    if len(secret_key) < 32 or secret_key.startswith("replace-this"):
        raise SystemExit("Set SECRET_KEY in the .env file to a long random string first!")


def init_services(app):
    init_extensions(app)
    init_db(app)
    init_security(app)
    init_access(app)
    vision.init_vision(app)
    init_learner_states(app)


def register_blueprints(app):
    blueprints = (main.bp, events.bp, auth.bp, survey.bp, sleepiness.bp, unit_test.bp,
                  vision.bp, fatigue.bp, *(m.bp for m in modules.REGISTRY))
    for blueprint in blueprints:
        app.register_blueprint(blueprint)
    errors.register_error_handlers(app)
