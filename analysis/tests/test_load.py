import pandas as pd
import pytest

from analysis import load

SETTINGS = {"participants": {"devices": ["A", "B"], "last_dev_account": {"A": 2, "B": 0}}}


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    monkeypatch.setattr(load, "section", SETTINGS.get)


def write(folder, device, name, rows):
    (folder / device).mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(folder / device / f"{name}.csv", index=False)


def test_devices_are_combined_even_with_different_columns(tmp_path):
    write(tmp_path, "A", "events", [{"device": "A", "account_id": 3, "rating": 5}])
    write(tmp_path, "B", "events", [{"device": "B", "account_id": 1, "ms": 900}])
    table = load.combined(tmp_path, "events")
    assert len(table) == 2 and {"rating", "ms"} <= set(table.columns)


def test_missing_device_folder_is_fine(tmp_path):
    write(tmp_path, "A", "events", [{"device": "A", "account_id": 3}])
    assert len(load.combined(tmp_path, "events")) == 1


def test_development_accounts_and_old_rows_are_left_out():
    frame = pd.DataFrame({"device": ["A", "A", "B", None], "account_id": [2, 3, 1, 9]})
    assert load.pilot_only(frame)["participant"].tolist() == ["A-3", "B-1"]


def test_time_is_counted_from_the_session_start():
    events = pd.DataFrame({"kind": ["session_started", "item_answered", "item_answered"],
                           "session_id": ["s1", "s1", "s2"], "t": [100.0, 130.0, 50.0]})
    timed = load.with_session_time(events, load.session_starts(events))
    assert timed["t_rel"].tolist()[:2] == [0.0, 30.0] and pd.isna(timed["t_rel"][2])
