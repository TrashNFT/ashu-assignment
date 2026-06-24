"""Week 4 — live test harness for the gesture module.

Shows the webcam feed with the detected gesture, the index-finger direction, and
which fingers are currently up. Use it to confirm all 6 gestures classify
correctly and stay stable as you move your hand toward/away from the camera.

    python Week4_GestureModule/test_gestures.py

Press q to quit.
"""

import os
import sys

import cv2

# Allow running this file directly (its folder holds gestures.py).
sys.path.insert(0, os.path.dirname(__file__))
from gestures import HandTracker, classify, fingers_up, pointing_direction  # noqa: E402


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        sys.exit("❌ Could not open webcam.")

    print("Try: FIST, OPEN_PALM, POINT, PEACE, THUMB, OK. Press q to quit.")
    with HandTracker(draw=True) as tracker:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            lm_list, hand_label = tracker.process(frame)

            gesture = "NO_HAND"
            direction = "-"
            up_str = ""
            if lm_list:
                gesture = classify(lm_list, hand_label)
                direction = pointing_direction(lm_list)
                up = fingers_up(lm_list, hand_label)
                up_str = " ".join(f.upper()[0] for f, v in up.items() if v) or "(none)"

            cv2.rectangle(frame, (0, 0), (w, 70), (0, 0, 0), -1)
            cv2.putText(frame, f"{gesture}", (10, 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            cv2.putText(frame, f"dir:{direction}  hand:{hand_label}  up:{up_str}",
                        (10, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

            cv2.imshow("Week 4 - Gesture test", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
