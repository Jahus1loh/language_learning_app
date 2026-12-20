import csv
import json

from src.lingua.export.events_csv import export_events, read_events

EVENTS = [
    {"kind": "session_started", "device": "A", "account_id": 1, "session_id": "s1", "t": 0.5},
    {"kind": "sleepiness_rated", "rating": 6, "device": "A", "account_id": 1,
     "session_id": "s1", "t": 1.0},
    {"kind": "fatigue_sample", "parts": [1, 2], "device": "A", "account_id": 1,
     "session_id": "s1", "t": 2.0},
]


def write_log(path, lines):
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def export(tmp_path, csv_path):
    export_events(read_events(tmp_path / "events.jsonl"), csv_path)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def test_one_row_per_event_with_common_columns_first(tmp_path):
    write_log(tmp_path / "events.jsonl", [json.dumps(event) for event in EVENTS])
    export(tmp_path, tmp_path / "out" / "events.csv")
    header = (tmp_path / "out" / "events.csv").read_text(encoding="utf-8").splitlines()[0]
    assert header == "device,account_id,session_id,t,time_utc,kind,parts,rating"


def test_missing_fields_stay_empty_and_lists_become_text(tmp_path):
    write_log(tmp_path / "events.jsonl", [json.dumps(event) for event in EVENTS])
    export(tmp_path, tmp_path / "events.csv")
    started, rated, sample = read_csv(tmp_path / "events.csv")
    assert started["rating"] == "" and rated["rating"] == "6"
    assert sample["parts"] == "[1, 2]"
    assert started["time_utc"] == "1970-01-01T00:00:00.500+00:00"


def test_broken_lines_are_skipped(tmp_path):
    write_log(tmp_path / "events.jsonl", [json.dumps(EVENTS[0]), '{"kind": "cut', "42"])
    assert len(read_events(tmp_path / "events.jsonl")) == 1
