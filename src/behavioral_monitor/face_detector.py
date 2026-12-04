
import ctypes
import sys

import cv2
import mediapipe as mp
from mediapipe.python import solution_base


def use_ascii_mediapipe_path():
    """MediaPipe's C++ loader on Windows can't open non-ASCII paths (e.g. C:\\Users\\Łukasz).
    It finds its model files next to solution_base.__file__, so point that at the
    ASCII 8.3 short form of the same path."""
    path = solution_base.__file__
    if sys.platform != "win32" or path.isascii():
        return
    buffer = ctypes.create_unicode_buffer(32768)
    if ctypes.windll.kernel32.GetShortPathNameW(path, buffer, len(buffer)) and buffer.value.isascii():
        solution_base.__file__ = buffer.value


class FaceDetector:
    def __init__(self):
        use_ascii_mediapipe_path()
        self.mp_face_mesh = mp.solutions.face_mesh

        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.mp_drawing = mp.solutions.drawing_utils

    def detect(self, frame):
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = self.face_mesh.process(rgb_frame)

        if results.multi_face_landmarks:
            return results.multi_face_landmarks[0]

        return None

    def close(self):
        self.face_mesh.close()
