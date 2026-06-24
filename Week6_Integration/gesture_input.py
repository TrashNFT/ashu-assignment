"""Week 6 — gesture input source.

A `GestureInput` with the SAME `poll()` interface as Week 5's `KeyboardInput`.
It owns the webcam + the Week 4 HandTracker, classifies the current gesture, and
returns an engine command. This is the whole adapter that lets a hand drive the
unchanged Snake engine.

Import paths reach back into Week 4 and Week 5 so nothing is duplicated.
"""

import os
import sys

import cv2

_HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(_HERE, "..", "Week4_GestureModule"))
sys.path.insert(0, os.path.join(_HERE, "..", "Week5_Game"))

from gestures import HandTracker, classify, pointing_direction  # noqa: E402
from snake_engine import UP, DOWN, LEFT, RIGHT, PAUSE, RESUME, NONE  # noqa: E402

# Map a pointing direction to an engine command.
_DIR_TO_CMD = {"UP": UP, "DOWN": DOWN, "LEFT": LEFT, "RIGHT": RIGHT}


class GestureInput:
    """Webcam-backed input source. Call poll() once per frame; close() at exit."""

    def __init__(self, camera_index=0, show_window=True):
        self.cap = cv2.VideoCapture(camera_index)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open webcam for GestureInput.")
        self.tracker = HandTracker(draw=True)
        self.show_window = show_window
        self.last_gesture = "NO_HAND"
        self.last_command = NONE

    def poll(self, events=None):
        """Grab a frame, classify, and return an engine command (or NONE)."""
        ok, frame = self.cap.read()
        if not ok:
            return NONE
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        lm_list, hand_label = self.tracker.process(frame)
        command = NONE
        gesture = "NO_HAND"

        if lm_list:
            gesture = classify(lm_list, hand_label)
            if gesture == "POINT":
                command = _DIR_TO_CMD.get(pointing_direction(lm_list), NONE)
            elif gesture == "FIST":
                command = PAUSE
            elif gesture == "OPEN_PALM":
                command = RESUME

        self.last_gesture = gesture
        self.last_command = command

        if self.show_window:
            cv2.rectangle(frame, (0, 0), (w, 40), (0, 0, 0), -1)
            cv2.putText(frame, f"{gesture} -> {command}", (10, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow("Camera (press q to quit)", frame)
            cv2.waitKey(1)

        return command

    def close(self):
        self.cap.release()
        self.tracker.close()
        if self.show_window:
            cv2.destroyAllWindows()
