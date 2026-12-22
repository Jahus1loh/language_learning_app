"""Reads every device's exported CSV files into one table per file, keeps only pilot
participants (and adopted development accounts, see [[participants.adopted]]) and adds
the columns the analysis needs: participant and t_rel."""
from dataclasses import dataclass

import pandas as pd

from analysis.frames import with_columns
from analysis.settings import project_path, section

FILES = ("events", "vision_metrics", "camera_sessions", "participants",
         "lesson_progress", "test_attempts")
TIME_COLUMNS = {"events": "t", "vision_metrics": "t", "camera_sessions": "started_t",
                "lesson_progress": "completed_t", "test_attempts": "taken_t"}
EVENT_FIELDS = ("type", "score", "total", "seconds")  # absent when nothing logged them


@dataclass
class StudyData:
    tables: dict  # file name (e.g. "events") -> DataFrame of all devices
    survey: pd.DataFrame | None  # questionnaire answers, None until survey.csv exists


def read_device(folder, name, device):
    """One device's file, its rows named after the folder even if logged under an older
    DEVICE_ID; rows without a device (logged before devices existed) stay unnamed."""
    path = folder / device / f"{name}.csv"
    if not path.exists():
        return pd.DataFrame()
    frame = pd.read_csv(path)
    return frame.assign(device=frame["device"].mask(frame["device"].notna(), device))


def combined(folder, name):
    """One table from every device's file (columns may differ slightly between devices)."""
    frames = [read_device(folder, name, device) for device in section("participants")["devices"]]
    frames = [frame for frame in frames if not frame.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def adopted():
    """[[participants.adopted]]: development accounts counted as a participant."""
    return section("participants").get("adopted", [])


def adopted_rows(frame, entry, time_column=None):
    """One adopted account's rows from its `since` on (all of them without a time column)."""
    rows = (frame["device"] == entry["device"]) & (frame["account_id"] == entry["account_id"])
    if time_column is None:
        return rows
    return rows & (frame[time_column] >= entry["since"].timestamp())


def is_pilot(frame, time_column=None):
    """A known device and an account above that device's development accounts, or an
    adopted account's rows."""
    last_dev = frame["device"].map(section("participants")["last_dev_account"]).fillna(0)
    pilot = frame["device"].notna() & (frame["account_id"] > last_dev)
    for entry in adopted():
        pilot |= adopted_rows(frame, entry, time_column)
    return pilot


def pilot_only(frame, time_column=None):
    """Pilot rows with a participant id such as "A-7" (account ids restart per device)."""
    if frame.empty:
        return frame
    frame = frame[is_pilot(frame, time_column)].copy()
    frame["participant"] = frame["device"] + "-" + frame["account_id"].astype(int).astype(str)
    return frame


def with_adopted_codes(participants):
    """Adopted accounts get their participant code (their login is not one)."""
    if participants.empty:
        return participants
    participants = participants.assign(code=participants["code"].astype(object))
    for entry in adopted():
        participants.loc[adopted_rows(participants, entry), "code"] = entry["code"]
    return participants


def session_starts(events):
    """{session_id: t of its first event}: session_started, or an adopted session's `since`."""
    return events.groupby("session_id")["t"].min()


def with_session_time(frame, starts):
    """t_rel: seconds since the row's session started (NaN without a known start)."""
    if frame.empty or "session_id" not in frame:
        return frame
    return frame.assign(t_rel=frame["t"] - frame["session_id"].map(starts))


def load_survey():
    path = project_path(section("paths")["survey_file"])
    return pd.read_csv(path) if path.exists() else None


def load_study():
    folder = project_path(section("paths")["export_dir"])
    tables = {name: pilot_only(combined(folder, name), TIME_COLUMNS.get(name)) for name in FILES}
    tables["participants"] = with_adopted_codes(tables["participants"])
    tables["events"] = with_columns(tables["events"], EVENT_FIELDS)
    starts = session_starts(tables["events"]) if not tables["events"].empty else {}
    for name in ("events", "vision_metrics"):
        tables[name] = with_session_time(tables[name], starts)
    return StudyData(tables, load_survey())
