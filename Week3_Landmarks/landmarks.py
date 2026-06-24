"""Week 3 — MediaPipe hand landmark detection & visualization.

Detects a hand, draws the 21-point skeleton, extracts the landmark coordinates,
and classifies 3 gestures (FIST, OPEN_PALM, POINT), printing them to the terminal
as the hand shape changes.

    python Week3_Landmarks/landmarks.py
    python Week3_Landmarks/landmarks.py --print-coords   # also dump all 21 coords

Press q to quit.

Uses the legacy mediapipe.solutions API (recommended on Python 3.11).
"""

import argparse
import sys
import time

import cv2

try:
    import mediapipe as mp
except ImportError:
    sys.exit("MediaPipe not installed. Run: pip install -r requirements.txt")

# Landmark index constants (see README for the full map).
WRIST = 0
TIP_IDS = {"thumb": 4, "index": 8, "middle": 12, "ring": 16, "pinky": 20}
PIP_IDS = {"index": 6, "middle": 10, "ring": 14, "pinky": 18}


def get_landmark_list(hand_landmarks, width, height):
    """Convert MediaPipe's normalised landmarks to a list of [id, x_px, y_px]."""
    lm_list = []
    for idx, lm in enumerate(hand_landmarks.landmark):
        lm_list.append([idx, int(lm.x * width), int(lm.y * height)])
    return lm_list


def fingers_up(lm_list, hand_label):
    """Return a dict of finger -> bool (extended).

    Four fingers use the y-axis test (tip above PIP). The thumb uses an x-axis
    test that depends on whether it's a Left or Right hand.
    """
    up = {}

    # Thumb: compare tip.x to the IP joint (id 3). Direction depends on handedness.
    thumb_tip_x = lm_list[TIP_IDS["thumb"]][1]
    thumb_ip_x = lm_list[3][1]
    if hand_label == "Right":
        up["thumb"] = thumb_tip_x > thumb_ip_x
    else:  # Left hand is mirrored
        up["thumb"] = thumb_tip_x < thumb_ip_x

    # Other four fingers: tip.y < pip.y means extended (y grows downward).
    for finger in ("index", "middle", "ring", "pinky"):
        tip_y = lm_list[TIP_IDS[finger]][2]
        pip_y = lm_list[PIP_IDS[finger]][2]
        up[finger] = tip_y < pip_y

    return up


def classify_gesture(up):
    """Classify FIST / OPEN_PALM / POINT from the fingers-up dict."""
    count = sum(up.values())
    if count == 0:
        return "FIST"
    if all(up.values()):
        return "OPEN_PALM"
    if up["index"] and not up["middle"] and not up["ring"] and not up["pinky"]:
        return "POINT"
    return "UNKNOWN"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--print-coords", action="store_true",
                        help="print all 21 landmark coordinates each frame")
    args = parser.parse_args()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        sys.exit("❌ Could not open webcam.")

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    mp_styles = mp.solutions.drawing_styles

    last_gesture = None
    prev_time = time.time()

    with mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    ) as hands:
        print("Show your hand. Watch the terminal for gestures. Press q to quit.")
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)  # selfie view
            h, w = frame.shape[:2]

            # MediaPipe wants RGB.
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            gesture = "NO_HAND"
            if results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                hand_label = results.multi_handedness[0].classification[0].label

                mp_draw.draw_landmarks(
                    frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                    mp_styles.get_default_hand_landmarks_style(),
                    mp_styles.get_default_hand_connections_style(),
                )

                lm_list = get_landmark_list(hand_landmarks, w, h)
                up = fingers_up(lm_list, hand_label)
                gesture = classify_gesture(up)

                if args.print_coords:
                    print("Landmarks:", lm_list)

            # Print only when the gesture changes, to keep the terminal readable.
            if gesture != last_gesture:
                print(f"Gesture: {gesture}")
                last_gesture = gesture

            now = time.time()
            fps = 1.0 / (now - prev_time) if now > prev_time else 0.0
            prev_time = now
            cv2.putText(frame, f"{gesture}", (10, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            cv2.putText(frame, f"FPS {fps:4.1f}", (10, h - 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)

            cv2.imshow("Week 3 - Hand Landmarks", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
