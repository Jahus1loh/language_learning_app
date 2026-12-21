import pandas as pd
import pytest

from analysis import camera

CAMERA = {"min_face_coverage": 0.5, "min_fps": 15, "calibration_seconds": 60,
          "compare_seconds": 30}


def window(t, coverage=1.0, frames=300, perclos=0.1):
    """One 15 s window; 300 frames with the face all the time = 20 FPS."""
    return {"device": "A", "session_id": "s1", "camera_session_id": 1, "t": t,
            "window_seconds": 15.0, "frames": frames, "face_coverage": coverage,
            "perclos": perclos, "blinks_per_minute": 12.0}


def test_real_fps_counts_only_the_time_with_a_face():
    windows = camera.with_fps(pd.DataFrame([window(15, coverage=0.5, frames=150)]))
    assert windows["fps"][0] == pytest.approx(20.0)


def test_poor_windows_are_excluded():
    rows = [window(15), window(30, coverage=0.4), window(45, frames=100),
            window(60, coverage=0.0, frames=0)]
    excluded = camera.checked_windows(pd.DataFrame(rows), CAMERA)["excluded"]
    assert excluded.tolist() == [False, True, True, True]


def test_quality_per_session():
    rows = [window(15), window(30, coverage=0.4, frames=120)]
    assert camera.quality(pd.DataFrame(rows), CAMERA).loc["s1", "percent_excluded"] == 50.0


def test_calibration_blink_rate_of_the_first_camera_session():
    cameras = pd.DataFrame({"session_id": ["s1", "s1"], "started_t": [10.0, 500.0],
                            "baseline_blinks_per_minute": [14.0, 20.0]})
    assert camera.calibration_blinks(cameras).to_dict() == {"s1": 14.0}


def test_first_and_last_minutes_after_calibration():
    cameras = pd.DataFrame({"device": ["A"], "camera_session_id": [1], "started_t": [0.0]})
    rows = [window(t, perclos=p) for t, p in [(45, 0.9), (75, 0.1), (90, 0.1), (150, 0.3), (165, 0.3)]]
    windows = camera.after_calibration(pd.DataFrame(rows), cameras, CAMERA)
    change = camera.first_and_last(windows, CAMERA["compare_seconds"], "perclos")
    assert change.loc["s1"].tolist() == pytest.approx([0.1, 0.3])
