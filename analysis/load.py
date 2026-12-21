"""Reads every device's exported CSV files into one table per file, keeps only pilot
participants and adds the columns the analysis needs: participant and t_rel."""
from dataclasses import dataclass

import pandas as pd

from analysis.settings import project_path, section

FILES = ("events", "vision_metrics", "camera_sessions", "participants",
         "lesson_progress", "test_attempts")


@dataclass
class StudyData:
    tables: dict  # file name (e.g. "events") -> DataFrame of all devices
    survey: pd.DataFrame | None  # questionnaire answers, None until survey.csv exists


def read_device(folder, name, device):
    path = folder / device / f"{name}.csv"
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def combined(folder, name):
    """One table from every device's file (columns may differ slightly between devices)."""
    frames = [read_device(folder, name, device) for device in section("participants")["devices"]]
    frames = [frame for frame in frames if not frame.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def is_pilot(frame):
    """A known device and an account above that device's development accounts."""
    last_dev = frame["device"].map(section("participants")["last_dev_account"]).fillna(0)
    return frame["device"].notna() & (frame["account_id"] > last_dev)


def pilot_only(frame):
    """Pilot rows with a participant id such as "A-7" (account ids restart per device)."""
    if frame.empty:
        return frame
    frame = frame[is_pilot(frame)].copy()
    frame["participant"] = frame["device"] + "-" + frame["account_id"].astype(int).astype(str)
    return frame


def session_starts(events):
    """{session_id: t of its session_started}."""
    started = events[events["kind"] == "session_started"]
    return started.groupby("session_id")["t"].min()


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
    tables = {name: pilot_only(combined(folder, name)) for name in FILES}
    starts = session_starts(tables["events"]) if not tables["events"].empty else {}
    for name in ("events", "vision_metrics"):
        tables[name] = with_session_time(tables[name], starts)
    return StudyData(tables, load_survey())
