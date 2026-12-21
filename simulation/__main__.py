"""uv run python -m simulation <command>, all against the simulation's own environment:

    setup    create the lingua_sim database (safe to re-run)
    server   start the app on the simulation port, with device SIM and its own data folder
    export   write the SIM data as CSV files (like `python -m src.lingua.export`)
    run      start the SIM app and run every scripted learner in real time
             (`run 60` for a quick 60-second check instead of session_seconds)
"""
import sys

from simulation.environment import use_simulation_environment
from simulation.settings import section

USAGE = "Usage: uv run python -m simulation {setup|server|export|run [seconds]}"


def setup():
    from simulation.database import create_database
    create_database(section("environment")["db_name"])
    print(f"Database {section('environment')['db_name']} is ready.")


def server():
    from src.lingua.app import create_app
    create_app().run(port=section("environment")["port"])


def export():
    from src.lingua.export.__main__ import main as export_main
    export_main()


def run(seconds=None):
    from simulation.run import run as run_learners
    run_learners(seconds)


COMMANDS = {"setup": setup, "server": server, "export": export, "run": run}


def main(arguments):
    command = COMMANDS.get(arguments[0] if arguments else "")
    if command is None:
        raise SystemExit(USAGE)
    use_simulation_environment()
    command(*arguments[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
