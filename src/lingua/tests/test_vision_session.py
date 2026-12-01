import pytest

pytest.importorskip("cv2")
from src.behavioral_monitor import camera as camera_module
from src.lingua.vision import session
from src.lingua.vision.monitor import CameraUnavailableError

DEAD, MISSING = "dead", "missing"


class FakeCamera:
    """Behaves as FakeCamera.kinds[camera_id] says: "ok", DEAD (no images) or missing."""
    kinds, released = {}, []

    def __init__(self, camera_id):
        if self.kinds.get(camera_id, MISSING) == MISSING:
            raise RuntimeError("Nie można uruchomić kamery")
        self.camera_id = camera_id

    def get_frame(self):
        return None if self.kinds[self.camera_id] == DEAD else "frame"

    def release(self):
        self.released.append(self.camera_id)


def fake_cameras(monkeypatch, kinds):
    """Install cameras that behave as `kinds` says; returns the list of released ids."""
    monkeypatch.setattr(FakeCamera, "kinds", kinds)
    monkeypatch.setattr(FakeCamera, "released", [])
    monkeypatch.setattr(camera_module, "Camera", FakeCamera)
    monkeypatch.setattr(session, "section", lambda name: {"camera_ids": [0, 1, 2]})
    return FakeCamera.released


def test_skips_a_camera_without_images(monkeypatch):
    released = fake_cameras(monkeypatch, {0: DEAD, 1: "ok"})
    assert session.open_camera().camera_id == 1
    assert released == [0]


def test_skips_a_camera_that_does_not_open(monkeypatch):
    fake_cameras(monkeypatch, {1: "ok"})
    assert session.open_camera().camera_id == 1


def test_stops_at_the_first_working_camera(monkeypatch):
    fake_cameras(monkeypatch, {0: "ok", 1: "ok"})
    assert session.open_camera().camera_id == 0


def test_reports_when_no_camera_delivers_an_image(monkeypatch):
    fake_cameras(monkeypatch, {0: DEAD})
    with pytest.raises(CameraUnavailableError, match="No camera delivered an image"):
        session.open_camera()
