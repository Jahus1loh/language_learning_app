"""MySQL tables -> CSV files. Uses its own read-only connection rather than the Flask
app, whose start-up would close camera sessions that are still running."""
import mysql.connector

from src.lingua.config.config import Config
from src.lingua.database.read_queries import read_query
from src.lingua.export.csv_files import utc_text, write_csv
from src.lingua.export.sessions import session_at

TABLES = {"participants": "export_participants", "camera_sessions": "export_camera_sessions",
          "lesson_progress": "export_lesson_progress", "test_attempts": "export_test_attempts"}


def fetch(connection, query_name):
    """(column names, rows as dicts), so an empty table still gets its header."""
    with connection.cursor(dictionary=True) as cursor:
        cursor.execute(read_query(query_name))
        return list(cursor.column_names), cursor.fetchall()


def export_table(connection, query_name, csv_path):
    """Every row gets the device, because account ids restart at 1 on every device."""
    columns, rows = fetch(connection, query_name)
    rows = [{"device": Config.DEVICE_ID, **row} for row in rows]
    write_csv(csv_path, rows, ["device", *columns])


def with_session(row, starts):
    return {"device": Config.DEVICE_ID, **row, "time_utc": utc_text(row["t"]),
            "session_id": session_at(starts, row["account_id"], row["t"])}


def export_vision_metrics(connection, csv_path, starts):
    columns, rows = fetch(connection, "export_vision_metrics")
    rows = [with_session(row, starts) for row in rows]
    write_csv(csv_path, rows, ["device", "session_id", *columns, "time_utc"])


def export_mysql(folder, starts):
    """Write the four tables and vision_metrics.csv into folder."""
    with mysql.connector.connect(**Config.DB_CONFIG) as connection:
        for name, query_name in TABLES.items():
            export_table(connection, query_name, folder / f"{name}.csv")
        export_vision_metrics(connection, folder / "vision_metrics.csv", starts)
