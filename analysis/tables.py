"""The report's tables, one row per session: Tab. 1 sessions, Tab. 2 camera quality,
Tab. 3 blink check (observer vs camera), Tab. 4 exploratory tests."""
import pandas as pd

from analysis.camera import (
    after_calibration,
    calibration_blinks,
    first_and_last,
    quality,
)
from analysis.frames import with_columns
from analysis.measures import TLX, session_measures, with_rtlx
from analysis.sessions import session_table, with_survey
from analysis.stats import correlation, paired_change

TAB1 = ["code", "session", "device", "age", "vision", "cefr", "level", "sleep_h", "kss_pre",
        "kss_post", "mental_pre", "mental_post", "rtlx", "answers", "percent_correct",
        "interventions_shown", "interventions_accepted", "mean_fatigue", "last_fatigue"]
COUNTS = ["answers", "interventions_shown", "interventions_accepted"]
TAB2 = ["code", "session", "median_fps", "median_face_coverage", "percent_excluded",
        "glasses", "light_ok", "camera_effect"]
TAB3 = ["code", "session", "blinks_counted", "blinks_detected", "difference"]
GLASSES = {1: "nie", 2: "tak", 3: "tak", 4: "nie"}  # codebook `vision`: 4 = contact lenses


def session_rows(study, settings):
    """Every session with its questionnaire row, measures, camera quality and blink rate."""
    events, cameras = study.tables["events"], study.tables["camera_sessions"]
    rows = with_survey(session_table(events, study.tables["participants"]), study.survey)
    rows = rows.join(session_measures(events, settings["figures"]["last_seconds"]), on="session_id")
    rows = rows.join(quality(study.tables["vision_metrics"], settings["camera"]), on="session_id")
    rows = rows.assign(blinks_detected=rows["session_id"].map(calibration_blinks(cameras)))
    rows = with_columns(rows, [*TAB1, *TAB2, *TAB3, *TLX])
    return with_rtlx(rows).sort_values(["code", "session"]).reset_index(drop=True)


def tab1(rows):
    return rows[TAB1].fillna({name: 0 for name in COUNTS})


def tab2(rows):
    return rows.assign(glasses=rows["vision"].map(GLASSES))[TAB2]


def tab3(rows):
    return rows.assign(difference=rows["blinks_detected"] - rows["blinks_counted"])[TAB3]


def camera_change(study, settings, column):
    """Per session: the camera indicator in the first vs the last minutes after calibration."""
    vision = study.tables["vision_metrics"]
    if vision.empty:
        return pd.DataFrame(columns=["first", "last"], dtype=float)
    windows = after_calibration(vision, study.tables["camera_sessions"], settings["camera"])
    return first_and_last(windows, settings["camera"]["compare_seconds"], column)


def questionnaire_tests(rows):
    return [paired_change("KSS: przed → po", rows["kss_pre"], rows["kss_post"]),
            paired_change("Zmęczenie 1–10: przed → po", rows["mental_pre"], rows["mental_post"])]


def camera_tests(study, settings):
    perclos, blinks = (camera_change(study, settings, name) for name in ("perclos", "blinks_per_minute"))
    return [paired_change("PERCLOS: pierwsze → ostatnie 2 min", perclos["first"], perclos["last"]),
            paired_change("Mrugnięcia/min: pierwsze → ostatnie 2 min", blinks["first"], blinks["last"])]


def score_tests(rows):
    return [correlation("Wynik zmęczenia (ostatnie 2 min) ~ KSS po", rows["last_fatigue"], rows["kss_post"]),
            correlation("Wynik zmęczenia (ostatnie 2 min) ~ RTLX", rows["last_fatigue"], rows["rtlx"])]


def tab4(rows, study, settings):
    return pd.DataFrame(questionnaire_tests(rows) + camera_tests(study, settings) + score_tests(rows))
