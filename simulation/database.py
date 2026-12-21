"""Creates the simulation's own MySQL database from the app's schema.sql."""
import mysql.connector

from simulation.settings import PROJECT_ROOT
from src.lingua.config.config import DB, db_config

SCHEMA_PATH = PROJECT_ROOT / "src" / "lingua" / "database" / "schema.sql"
REAL_DB_MSG = "Refusing to use the real database {name!r} for the simulation."
NOT_SIM_MSG = "Refusing to drop {name!r}: only a database whose name ends in '_sim' is dropped."


def refuse_real_database(db_name):
    if db_name == DB["name"]:
        raise SystemExit(REAL_DB_MSG.format(name=db_name))


def schema_statements(db_name):
    """schema.sql with the real database name replaced, split into single statements."""
    refuse_real_database(db_name)
    text = SCHEMA_PATH.read_text(encoding="utf-8").replace(f"`{DB['name']}`", f"`{db_name}`")
    return [statement for statement in text.split(";\n") if statement.strip()]


def create_database(db_name):
    """Re-running is safe: schema.sql only creates what does not exist yet."""
    server = {**db_config(), "database": None}
    with mysql.connector.connect(**server) as connection, connection.cursor() as cursor:
        for statement in schema_statements(db_name):
            cursor.execute(statement)


def droppable(db_name):
    """The name back, only if it is a simulation database and never the real one."""
    refuse_real_database(db_name)
    if not db_name.endswith("_sim"):
        raise SystemExit(NOT_SIM_MSG.format(name=db_name))
    return db_name


def drop_database(db_name):
    server = {**db_config(), "database": None}
    with mysql.connector.connect(**server) as connection, connection.cursor() as cursor:
        cursor.execute(f"DROP DATABASE IF EXISTS `{droppable(db_name)}`")
