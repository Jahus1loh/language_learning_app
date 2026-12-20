"""uv run python -m src.lingua.export -> CSV files in data/export/<DEVICE_ID>/."""
import mysql.connector

from src.lingua.config.config import Config
from src.lingua.config.settings import section
from src.lingua.events import EVENTS_FILE
from src.lingua.export.events_csv import export_events, read_events
from src.lingua.export.mysql_tables import export_mysql
from src.lingua.export.sessions import session_starts

NO_DB_MSG = "MySQL is not reachable ({error}); only events.csv was written."


def export_folder():
    return Config.DATA_DIR / section("export")["folder"] / Config.DEVICE_ID


def export_database(folder, events):
    try:
        export_mysql(folder, session_starts(events))
        print("MySQL tables -> 5 CSV files")
    except mysql.connector.Error as error:
        print(NO_DB_MSG.format(error=error))


def main():
    folder, events = export_folder(), read_events(Config.DATA_DIR / EVENTS_FILE)
    export_events(events, folder / "events.csv")
    print(f"{len(events)} events -> events.csv")
    export_database(folder, events)
    print(f"Files are in {folder}")


if __name__ == "__main__":
    main()
