import csv

from src.lingua.config.config import Config
from src.lingua.export.mysql_tables import coded, export_table, export_vision_metrics
from src.lingua.export.sessions import session_at, session_starts

EVENTS = [{"kind": "session_started", "account_id": 1, "session_id": "early", "t": 100.0},
          {"kind": "item_answered", "account_id": 1, "t": 150.0},
          {"kind": "session_started", "account_id": 1, "session_id": "late", "t": 200.0},
          {"kind": "session_started", "account_id": 2, "session_id": "other", "t": 120.0}]


class FakeCursor:
    def __init__(self, columns, rows):
        self.column_names, self.rows = columns, rows

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, query):
        self.query = query

    def fetchall(self):
        return self.rows


class FakeConnection:
    def __init__(self, columns, rows):
        self.columns, self.rows = columns, rows

    def cursor(self, dictionary):
        return FakeCursor(self.columns, self.rows)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def test_camera_rows_belong_to_the_last_login_before_them():
    starts = session_starts(EVENTS)
    assert session_at(starts, 1, 150) == "early" and session_at(starts, 1, 250) == "late"
    assert session_at(starts, 2, 150) == "other"


def test_rows_before_any_login_have_no_session():
    assert session_at(session_starts(EVENTS), 1, 50) is None
    assert session_at(session_starts(EVENTS), 3, 150) is None


def test_every_table_row_gets_the_device(tmp_path):
    connection = FakeConnection(["account_id", "level"], [{"account_id": 1, "level": "B1"}])
    export_table(connection, tmp_path / "participants.csv", {}, "export_participants")
    assert read_csv(tmp_path / "participants.csv") == [
        {"device": Config.DEVICE_ID, "account_id": "1", "level": "B1"}]


def test_empty_table_still_has_its_header(tmp_path):
    export_table(FakeConnection(["account_id", "level"], []), tmp_path / "participants.csv",
                 {}, "export_participants")
    header = (tmp_path / "participants.csv").read_text(encoding="utf-8").strip()
    assert header == "device,account_id,level"


def test_camera_rows_get_login_session_and_readable_time(tmp_path):
    connection = FakeConnection(["account_id", "t", "perclos"],
                                [{"account_id": 1, "t": 210, "perclos": 4.5}])
    export_vision_metrics(connection, tmp_path / "vision.csv", session_starts(EVENTS))
    row = read_csv(tmp_path / "vision.csv")[0]
    assert row["session_id"] == "late" and row["perclos"] == "4.5"
    assert row["time_utc"] == "1970-01-01T00:03:30.000+00:00"


def test_timed_rows_get_the_login_session_they_happened_in(tmp_path):
    connection = FakeConnection(["account_id", "taken_t"], [{"account_id": 1, "taken_t": 150}])
    export_table(connection, tmp_path / "tests.csv", session_starts(EVENTS),
                 "export_test_attempts", "taken_t")
    assert read_csv(tmp_path / "tests.csv") == [
        {"device": Config.DEVICE_ID, "session_id": "early", "account_id": "1", "taken_t": "150"}]


def test_rows_without_a_time_have_no_session():
    assert session_at(session_starts(EVENTS), 1, None) is None


def test_only_participant_codes_leave_the_database(tmp_path):
    rows = [{"account_id": 1, "username": "P01A"}, {"account_id": 2, "username": "lukasz"}]
    export_table(FakeConnection(["account_id", "username"], rows), tmp_path / "participants.csv",
                 {}, "export_participants")
    exported = read_csv(tmp_path / "participants.csv")
    assert [row["code"] for row in exported] == ["P01A", ""]
    assert "lukasz" not in (tmp_path / "participants.csv").read_text(encoding="utf-8")


def test_simulated_logins_are_codes_but_lookalikes_are_not():
    rows = [{"username": name} for name in ("S01", "P01A", "Sam1", "P01", "S01A")]
    assert [coded(row)["code"] for row in rows] == ["S01", "P01A", "", "", ""]
