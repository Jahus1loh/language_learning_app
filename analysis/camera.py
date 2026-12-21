"""Camera windows: real FPS, windows too poor to use, quality per session (Tab. 2), the
calibration blink rate (Tab. 3) and the indicators in the first vs last minutes."""
import pandas as pd

QUALITY = ["median_fps", "median_face_coverage", "percent_excluded"]


def with_fps(vision):
    """Real FPS = frames / face_coverage / window_seconds (frames counts face frames only)."""
    coverage = vision["face_coverage"].where(vision["face_coverage"] > 0)
    return vision.assign(fps=vision["frames"] / coverage / vision["window_seconds"])


def checked_windows(vision, camera):
    """Every window with its FPS and `excluded` (face seen too little, or too slow)."""
    windows = with_fps(vision)
    poor = (windows["face_coverage"] < camera["min_face_coverage"]) | ~(windows["fps"] >= camera["min_fps"])
    return windows.assign(excluded=poor)


def quality(vision, camera):
    """Tab. 2 per session: median FPS and face coverage, % of windows excluded."""
    if vision.empty:
        return pd.DataFrame(columns=QUALITY)
    grouped = checked_windows(vision, camera).groupby("session_id")
    return pd.DataFrame({"median_fps": grouped["fps"].median(),
                         "median_face_coverage": grouped["face_coverage"].median(),
                         "percent_excluded": 100 * grouped["excluded"].mean()})


def calibration_blinks(camera_sessions):
    """{session_id: blinks per minute measured in the calibration} (first camera session)."""
    if camera_sessions.empty:
        return pd.Series(dtype=float)
    first = camera_sessions.sort_values("started_t").drop_duplicates("session_id")
    return first.set_index("session_id")["baseline_blinks_per_minute"]


def camera_starts(windows, camera_sessions):
    """When each window's camera session started (camera ids are per laptop)."""
    starts = camera_sessions.set_index(["device", "camera_session_id"])["started_t"]
    keys = pd.MultiIndex.from_frame(windows[["device", "camera_session_id"]])
    return pd.Series(starts.reindex(keys).to_numpy(), index=windows.index)


def after_calibration(vision, camera_sessions, camera):
    """Usable windows after the calibration; `since` = seconds since the camera started."""
    windows = checked_windows(vision, camera)
    since = windows["t"] - camera_starts(windows, camera_sessions)
    usable = (since > camera["calibration_seconds"]) & ~windows["excluded"]
    return windows[usable].assign(since=since[usable])


def first_and_last(windows, seconds, column):
    """Per session: median `column` in its first and in its last `seconds` of windows."""
    grouped = windows.groupby("session_id")["since"]
    first = windows[windows["since"] <= grouped.transform("min") + seconds]
    last = windows[windows["since"] >= grouped.transform("max") - seconds]
    return pd.DataFrame({"first": first.groupby("session_id")[column].median(),
                         "last": last.groupby("session_id")[column].median()})
