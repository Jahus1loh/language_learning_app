import pytest

pytest.importorskip("mediapipe")
from src.lingua.vision.camera_thread import CameraThread


class FakeFrame:
    shape = (480, 640, 3)


class FakeCamera:
    def __init__(self, frame):
        self.frame, self.released = frame, False

    def get_frame(self):
        return self.frame

    def release(self):
        self.released = True


class FakeTracker:
    def __init__(self):
        self.seen = []

    def process(self, features, now):
        self.seen.append(features)


class FakeDetector:
    def __init__(self, landmarks):
        self.landmarks = landmarks

    def detect(self, frame):
        return self.landmarks


class FakeExtractor:
    def extract(self, landmarks, shape):
        return {"from": landmarks, "shape": shape}


def step(frame, landmarks):
    tracker = FakeTracker()
    CameraThread(FakeCamera(frame), tracker, None).step(FakeDetector(landmarks), FakeExtractor())
    return tracker.seen


def test_frame_with_face_passes_features_on():
    assert step(FakeFrame(), "face") == [{"from": "face", "shape": FakeFrame.shape}]


def test_frame_without_face_counts_as_missing():
    assert step(FakeFrame(), None) == [None]


def test_failed_frame_is_skipped():
    assert step(None, "face") == []


def test_stopped_thread_does_not_run():
    thread = CameraThread(FakeCamera(None), FakeTracker(), None)
    thread.stop()
    assert not thread._should_run()
