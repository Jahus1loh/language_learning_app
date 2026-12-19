"""Writes rows (dicts) to a CSV file with a header, and formats times for it."""
import csv
from datetime import UTC, datetime


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def utc_text(t):
    """Unix time as readable UTC, e.g. 2026-12-19T10:15:30.250+00:00."""
    return datetime.fromtimestamp(float(t), UTC).isoformat(timespec="milliseconds")
