"""Starts a learner's camera session: open camera, create the DB row, start the thread.
cv2 and mediapipe are imported here, only when a session really starts."""
import time

from src.lingua import vision
from src.lingua.config.settings import section
from src.lingua.database import vision as vision_db
from src.lingua.vision.monitor import CameraUnavailableError
from src.lingua.vision.store import SessionStore
from src.lingua.vision.tracker import SessionTracker


def open_camera():
    if not vision.available():
        raise CameraUnavailableError("Camera libraries are not installed (uv sync --extra vision).")
    from src.behavioral_monitor.camera import Camera
    try:
        return Camera(section("vision")["camera_id"])
    except RuntimeError as error:
        raise CameraUnavailableError("The camera could not be opened.") from error


def new_store(app, camera, account_id):
    """The session's store; releases the camera if the DB row can't be created."""
    try:
        return SessionStore(app, vision_db.start_session(account_id))
    except Exception:
        camera.release()
        raise


def start_camera_session(app, account_id):
    from src.lingua.vision.camera_thread import CameraThread
    camera = open_camera()
    store = new_store(app, camera, account_id)
    thread = CameraThread(camera, SessionTracker(time.monotonic(), store), store)
    thread.start()
    return thread
