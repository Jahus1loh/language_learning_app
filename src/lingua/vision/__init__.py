"""Camera-based fatigue features (stage E2).

Wraps the colleague's `src/behavioral_monitor` code without changing it.
The camera libraries are an optional extra (`uv sync --extra vision`), so the
app keeps working on behavioural signals alone when they are missing."""
from importlib.util import find_spec

CAMERA_LIBRARIES = ("cv2", "mediapipe", "numpy")


def available():
    """True if every library the camera pipeline needs is installed."""
    return all(find_spec(name) for name in CAMERA_LIBRARIES)
