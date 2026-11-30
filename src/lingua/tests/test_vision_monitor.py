import pytest

from src.lingua.vision.monitor import CameraBusyError, Monitor


class FakeThread:
    def __init__(self):
        self.alive, self.touched = True, 0

    def is_alive(self):
        return self.alive

    def stop(self):
        self.alive = False

    def touch(self):
        self.touched += 1

    def snapshot(self):
        return {"state": "calibrating"}


def monitor():
    return Monitor(lambda app, account_id: FakeThread())


def test_status_is_off_without_a_session():
    assert monitor().status(1) == {"state": "off"}


def test_status_touches_the_running_thread():
    camera = monitor()
    camera.start(None, 1)
    assert camera.status(1) == {"state": "calibrating"}
    assert camera.thread.touched == 1


def test_second_learner_is_refused():
    camera = monitor()
    camera.start(None, 1)
    with pytest.raises(CameraBusyError):
        camera.start(None, 2)


def test_starting_twice_keeps_the_same_thread():
    camera = monitor()
    camera.start(None, 1)
    first = camera.thread
    camera.start(None, 1)
    assert camera.thread is first


def test_only_the_owner_can_stop():
    camera = monitor()
    camera.start(None, 1)
    camera.stop(2)
    assert camera.owned_by(1)
    camera.stop(1)
    assert camera.status(1) == {"state": "off"}
