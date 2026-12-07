"""One camera per server: at most one learner's camera session runs at a time."""
import threading

from src.lingua.config.settings import section


class CameraBusyError(Exception):
    """The camera is already used by another learner's session."""


class CameraUnavailableError(Exception):
    """The camera could not be opened, or the camera libraries are missing."""


class Monitor:
    """`start_thread(app, account_id)` opens the camera and returns a started CameraThread."""

    def __init__(self, start_thread):
        self.start_thread = start_thread
        self.lock = threading.Lock()
        self.thread = self.account_id = None

    def _running(self):
        return self.thread is not None and self.thread.is_alive()

    def owned_by(self, account_id):
        return self._running() and self.account_id == account_id

    def start(self, app, account_id):
        with self.lock:
            if self._running() and self.account_id != account_id:
                raise CameraBusyError
            if not self._running():
                self.thread, self.account_id = self.start_thread(app, account_id), account_id

    def stop(self, account_id):
        """Stop this learner's session and wait until its last row is saved."""
        with self.lock:
            if self.owned_by(account_id):
                self.thread.stop()
                self.thread.join(section("vision")["stop_wait_seconds"])

    def status(self, account_id):
        """The live snapshot, or state 'off' when this learner has no running session."""
        if not self.owned_by(account_id):
            return {"state": "off"}
        self.thread.touch()
        return self.thread.snapshot()

    def last_minute(self, account_id):
        """(last minute means, baseline) of this learner's camera, or (None, None) when off."""
        return self.thread.last_minute() if self.owned_by(account_id) else (None, None)
