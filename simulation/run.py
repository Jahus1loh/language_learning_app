"""`python -m simulation run [seconds]`: starts the app with the simulation settings in a
background thread and runs every scripted learner against it at the same time, in real
time (session_seconds each, or the given number of seconds for a quick check)."""
import logging
import threading
import time
from urllib.request import urlopen

from simulation.browser import Browser
from simulation.course import units_from
from simulation.learner import SimulatedLearner
from simulation.persona import Persona
from simulation.settings import load_settings, section

SERVER_START_ATTEMPTS = 50  # 0.2 s apart


def base_url():
    return f"http://127.0.0.1:{section('environment')['port']}"


def start_server(app):
    logging.getLogger("werkzeug").setLevel(logging.WARNING)  # no line per request
    options = {"port": section("environment")["port"], "use_reloader": False, "threaded": True}
    threading.Thread(target=app.run, kwargs=options, daemon=True).start()


def wait_until_up(url):
    for _ in range(SERVER_START_ATTEMPTS):
        try:
            return urlopen(url, timeout=1).close()
        except OSError:
            time.sleep(0.2)
    raise SystemExit(f"The simulation server did not start at {url}.")


def learner_settings(session_seconds, inactive_seconds):
    run = {**section("run"), **({"session_seconds": session_seconds} if session_seconds else {})}
    return {"run": run, "breaks": section("breaks"), "inactive_seconds": inactive_seconds}


def make_learner(entry, units, settings):
    return SimulatedLearner(Browser(base_url()), Persona(entry), units_from(units, entry["level"]),
                            settings)


def run_learners(learners):
    threads = [threading.Thread(target=learner.run_session) for learner in learners]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


def run(seconds=None):
    from src.lingua.app import create_app
    from src.lingua.config.settings import section as app_section
    app = create_app()
    start_server(app)
    wait_until_up(base_url())
    settings = learner_settings(int(seconds) if seconds else None,
                                app_section("activity")["inactive_seconds"])
    units = app.extensions["store"].units
    run_learners([make_learner(entry, units, settings) for entry in load_settings()["learners"]])
