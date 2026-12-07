"""Background thread: camera frame -> face landmarks -> features -> SessionTracker.
Uses the colleague's Camera, FaceDetector and FeatureExtractor unchanged."""
import threading
import time

from src.behavioral_monitor.face_detector import FaceDetector
from src.lingua.config.settings import section
from src.lingua.vision.extractor import build_extractor


class CameraThread(threading.Thread):
    def __init__(self, camera, tracker, store):
        super().__init__(daemon=True, name="vision-camera")
        self.camera, self.tracker, self.store = camera, tracker, store
        self.idle_limit = section("vision")["idle_stop_seconds"]
        self.stopping = threading.Event()
        self.touch()

    def touch(self):
        """The page asked for the status, so someone is still watching."""
        self.last_touch = time.monotonic()

    def stop(self):
        self.stopping.set()

    def snapshot(self):
        return self.tracker.snapshot(time.monotonic())

    def last_minute(self):
        return self.tracker.last_minute()

    def _should_run(self):
        idle = time.monotonic() - self.last_touch > self.idle_limit
        return not (self.stopping.is_set() or idle)

    def run(self):
        detector = FaceDetector()
        try:
            self._loop(detector, build_extractor())
        finally:
            self._finish(detector)

    def _loop(self, detector, extractor):
        while self._should_run():
            self.step(detector, extractor)

    def step(self, detector, extractor):
        frame = self.camera.get_frame()
        if frame is None:
            return
        landmarks = detector.detect(frame)
        features = extractor.extract(landmarks, frame.shape) if landmarks else None
        self.tracker.process(features, time.monotonic())

    def _finish(self, detector):
        self.camera.release()
        detector.close()
        self.tracker.flush(time.monotonic())
        self.store.end()
