"""events.jsonl -> events.csv: one row per event, one column per field.
Fields an event does not have stay empty (e.g. "rating" outside sleepiness_rated)."""
import json
from datetime import UTC, datetime

from src.lingua.export.csv_files import write_csv

FIRST_COLUMNS = ["device", "account_id", "session_id", "t", "time_utc", "kind"]


def parse_line(line):
    """The event as a dict, or None for a broken line (e.g. cut off by a crash)."""
    try:
        event = json.loads(line)
    except ValueError:
        return None
    return event if isinstance(event, dict) and "t" in event else None


def read_events(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return [event for event in map(parse_line, lines) if event]


def flat(value):
    """Lists and dicts become JSON text, so every cell holds one value."""
    return json.dumps(value) if isinstance(value, list | dict) else value


def as_row(event):
    """The event with flat cells and a readable UTC time next to the Unix time t."""
    time_utc = datetime.fromtimestamp(event["t"], UTC).isoformat(timespec="milliseconds")
    return {**{key: flat(value) for key, value in event.items()}, "time_utc": time_utc}


def columns(rows):
    """FIRST_COLUMNS, then every other field in alphabetical order."""
    others = {key for row in rows for key in row} - set(FIRST_COLUMNS)
    return FIRST_COLUMNS + sorted(others)


def export_events(events_path, csv_path):
    """Write events.csv and return how many events it holds."""
    rows = [as_row(event) for event in read_events(events_path)]
    write_csv(csv_path, rows, columns(rows))
    return len(rows)
