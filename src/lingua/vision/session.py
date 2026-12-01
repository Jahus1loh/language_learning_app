"""Starts a learner's camera session: open camera, create the DB row, start the thread.
cv2 and mediapipe are imported here, only when a session really starts."""
import time

from src.lingua import vision
from src.lingua.config.settings import section
from src.lingua.database import vision as vision_db
from src.lingua.vision.monitor import CameraUnavailableError
from src.lingua.vision.store import SessionStore
from src.lingua.vision.tracker import SessionTracker

NO_LIBRARIES_MSG = "Camera libraries are not installed (uv sync --extra vision)."
NO_IMAGE_MSG = ("No camera delivered an image. Check that it is not used by another app and is "
                "allowed in System Settings > Privacy & Security > Camera.")


def try_camera(camera_id):
    """The colleague's Camera if it opens AND delivers an image, else None.
    (A Continuity iPhone camera opens fine but sends nothing.)"""
    from src.behavioral_monitor.camera import Camera
    try:
        camera = Camera(camera_id)
    except RuntimeError:
        return None
    if camera.get_frame() is None:
        return camera.release()
    return camera


def open_camera():
    if not vision.available():
        raise CameraUnavailableError(NO_LIBRARIES_MSG)
    cameras = (try_camera(camera_id) for camera_id in section("vision")["camera_ids"])
    camera = next(filter(None, cameras), None)
    if camera is None:
        raise CameraUnavailableError(NO_IMAGE_MSG)
    return camera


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
