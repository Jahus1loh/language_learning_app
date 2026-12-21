"""Points the app at the simulation's database, data folder and device id. Call it before
anything imports src.lingua: its config reads these values once, at import."""
import os

from simulation.settings import section


def simulation_variables():
    environment = section("environment")
    return {"DB_NAME": environment["db_name"], "DEVICE_ID": environment["device_id"],
            "DATA_DIR": environment["data_dir"]}


def use_simulation_environment():
    """Set before the app loads .env, so these win (load_dotenv keeps existing values)."""
    os.environ.update(simulation_variables())
