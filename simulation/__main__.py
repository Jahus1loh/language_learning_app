"""uv run python -m simulation <command>, all against the simulation's own environment:

    setup    create the lingua_sim database (safe to re-run)
    reset    delete the simulation's data (drop lingua_sim, delete src/lingua/data/sim),
             then set up again; use it before a new dry run
    server   start the app on the simulation port, with device SIM and its own data folder
    export   write the SIM data as CSV files (like `python -m src.lingua.export`)
    run      start the SIM app and run every scripted learner in real time
             (`run 60` for a quick 60-second check instead of session_seconds)
    survey   write the learners' made-up questionnaire answers (labelled SIMULATED)
"""
import sys

from simulation.environment import use_simulation_environment
from simulation.settings import PROJECT_ROOT, section

USAGE = "Usage: uv run python -m simulation {setup|reset|server|export|run [seconds]|survey}"


def setup():
    from simulation.database import create_database
    create_database(section("environment")["db_name"])
    print(f"Database {section('environment')['db_name']} is ready.")


def reset():
    from simulation.database import drop_database
    from simulation.folder import remove_data_folder
    drop_database(section("environment")["db_name"])
    remove_data_folder(section("environment")["data_dir"])
    print("Simulation database and data folder removed.")
    setup()


def server():
    from src.lingua.app import create_app
    create_app().run(port=section("environment")["port"])


def export():
    from src.lingua.export.__main__ import main as export_main
    export_main()


def run(seconds=None):
    from simulation.run import run as run_learners
    run_learners(seconds)


def survey():
    from simulation.survey import write_survey
    path = PROJECT_ROOT / section("analysis")["paths"]["survey_file"]
    write_survey(path, section("learners"), section("survey"))
    print(f"Simulated questionnaire answers written to {path}.")


COMMANDS = {"setup": setup, "reset": reset, "server": server, "export": export, "run": run,
            "survey": survey}


def main(arguments):
    command = COMMANDS.get(arguments[0] if arguments else "")
    if command is None:
        raise SystemExit(USAGE)
    use_simulation_environment()
    command(*arguments[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
