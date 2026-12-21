"""MySQL tables -> CSV files. Uses its own read-only connection rather than the Flask
app, whose start-up would close camera sessions that are still running."""
import re

import mysql.connector

from src.lingua.config.config import Config
from src.lingua.config.settings import section
from src.lingua.database.read_queries import read_query
from src.lingua.export.csv_files import utc_text, write_csv
from src.lingua.export.sessions import session_at

# name -> (query, the time column that places a row in a login session; None = per account)
TABLES = {"participants": ("export_participants", None),
          "camera_sessions": ("export_camera_sessions", "started_t"),
          "lesson_progress": ("export_lesson_progress", "completed_t"),
          "test_attempts": ("export_test_attempts", "taken_t")}


def fetch(connection, query_name):
    """(column names, rows as dicts), so an empty table still gets its header."""
    with connection.cursor(dictionary=True) as cursor:
        cursor.execute(read_query(query_name))
        return list(cursor.column_names), cursor.fetchall()


def coded(row):
    """The login becomes the participant code if it is one (e.g. P01A), else nothing,
    so real names of other accounts never leave the database."""
    login = row.pop("username", None) or ""
    pattern = section("study")["participant_code_pattern"]
    return {**row, "code": login if re.fullmatch(pattern, login) else ""}


def labelled(row, starts, time_column):
    """Every row gets the device (account ids restart at 1 on every device) and, if it
    has a time, the login session it happened in."""
    row = {"device": Config.DEVICE_ID, **(coded(row) if "username" in row else row)}
    if time_column:
        row["session_id"] = session_at(starts, row["account_id"], row[time_column])
    return row


def export_table(connection, csv_path, starts, query_name, time_column=None):
    columns, rows = fetch(connection, query_name)
    rows = [labelled(row, starts, time_column) for row in rows]
    session_column = ["session_id"] if time_column else []
    columns = ["code" if column == "username" else column for column in columns]
    write_csv(csv_path, rows, ["device", *session_column, *columns])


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
        for name, (query_name, time_column) in TABLES.items():
            export_table(connection, folder / f"{name}.csv", starts, query_name, time_column)
        export_vision_metrics(connection, folder / "vision_metrics.csv", starts)
