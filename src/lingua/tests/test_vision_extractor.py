import pytest

from src.lingua import vision

pytest.importorskip("numpy")
from src.lingua.vision.extractor import build_extractor, extractor_settings


def test_vision_libraries_are_detected():
    assert vision.available()


def test_extractor_uses_thresholds_from_conf():
    extractor = build_extractor()
    assert extractor.ear_threshold == extractor_settings()["ear_threshold"]
    assert extractor.min_yawn_duration == extractor_settings()["min_yawn_duration"]


def test_perclos_threshold_follows_ear_threshold():
    extractor = build_extractor()
    assert extractor.perclos_threshold == extractor.ear_threshold
