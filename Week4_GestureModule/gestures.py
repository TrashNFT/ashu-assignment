"""Week 4 — reusable gesture module.

The public API is intentionally small and stable so later weeks can import it:

    from gestures import HandTracker, classify, Landmarks

    tracker = HandTracker()
    lm_list, hand_label = tracker.process(frame)      # frame is a BGR image
    if lm_list:
        gesture = classify(lm_list, hand_label)

`lm_list` is a list of [id, x_px, y_px] for the 21 landmarks (same shape as
Week 3). All classification is built from three geometry primitives — finger
elevation, Euclidean distance, and relative position — with distances normalised
by hand scale so they work at any distance from the camera.
"""

import math
import sys

try:
    import cv2
except ImportError:
    cv2 = None  # Only HandTracker needs OpenCV; classify()/geometry don't.

try:
    import mediapipe as mp
except ImportError:
    mp = None  # HandTracker will raise a clear error; classify() still works.

# --- Landmark indices ------------------------------------------------------
WRIST = 0
THUMB_TIP, THUMB_IP = 4, 3
INDEX_TIP, INDEX_PIP, INDEX_MCP = 8, 6, 5
MIDDLE_TIP, MIDDLE_PIP, MIDDLE_MCP = 12, 10, 9
RING_TIP, RING_PIP = 16, 14
PINKY_TIP, PINKY_PIP = 20, 18

TIP_IDS = {"thumb": THUMB_TIP, "index": INDEX_TIP, "middle": MIDDLE_TIP,
           "ring": RING_TIP, "pinky": PINKY_TIP}
PIP_IDS = {"index": INDEX_PIP, "middle": MIDDLE_PIP,
           "ring": RING_PIP, "pinky": PINKY_PIP}

# The OK / pinch threshold, as a fraction of the wrist->middle-MCP length.
PINCH_RATIO = 0.45

GESTURES = ("FIST", "OPEN_PALM", "POINT", "PEACE", "THUMB", "OK")


# --- Geometry primitives ---------------------------------------------------
def _xy(lm_list, idx):
    return lm_list[idx][1], lm_list[idx][2]


def distance(lm_list, a, b):
    """Euclidean pixel distance between landmark a and landmark b."""
    ax, ay = _xy(lm_list, a)
    bx, by = _xy(lm_list, b)
    return math.hypot(ax - bx, ay - by)


def hand_scale(lm_list):
    """Reference length that scales with the hand (wrist -> middle MCP).

    Dividing other distances by this makes them invariant to how close the hand
    is to the camera. Never returns zero.
    """
    return max(distance(lm_list, WRIST, MIDDLE_MCP), 1e-6)


def fingers_up(lm_list, hand_label):
    """Dict finger -> bool extended. Thumb uses x (handedness), others use y."""
    up = {}

    thumb_tip_x = lm_list[THUMB_TIP][1]
    thumb_ip_x = lm_list[THUMB_IP][1]
    if hand_label == "Right":
        up["thumb"] = thumb_tip_x > thumb_ip_x
    else:
        up["thumb"] = thumb_tip_x < thumb_ip_x

    for finger in ("index", "middle", "ring", "pinky"):
        tip_y = lm_list[TIP_IDS[finger]][2]
        pip_y = lm_list[PIP_IDS[finger]][2]
        up[finger] = tip_y < pip_y

    return up


# --- Classification --------------------------------------------------------
def classify(lm_list, hand_label="Right"):
    """Classify a hand pose into one of GESTURES, or "UNKNOWN".

    Args:
        lm_list: list of [id, x_px, y_px] for 21 landmarks.
        hand_label: "Left" or "Right" (from MediaPipe handedness).
    """
    if not lm_list or len(lm_list) < 21:
        return "UNKNOWN"

    up = fingers_up(lm_list, hand_label)
    four = up["index"] + up["middle"] + up["ring"] + up["pinky"]

    # OK sign first: thumb & index pinched, regardless of the other fingers.
    pinch = distance(lm_list, THUMB_TIP, INDEX_TIP) / hand_scale(lm_list)
    if pinch < PINCH_RATIO and up["middle"] and up["ring"] and up["pinky"]:
        return "OK"

    if four == 0 and not up["thumb"]:
        return "FIST"
    if four == 4 and up["thumb"]:
        return "OPEN_PALM"
    if up["index"] and four == 1:
        return "POINT"
    if up["index"] and up["middle"] and not up["ring"] and not up["pinky"]:
        return "PEACE"
    if up["thumb"] and four == 0:
        return "THUMB"
    return "UNKNOWN"


def pointing_direction(lm_list):
    """Return UP/DOWN/LEFT/RIGHT for the index finger vector (MCP -> tip).

    Useful for the game in Week 6. Picks the dominant axis.
    """
    tip_x, tip_y = _xy(lm_list, INDEX_TIP)
    mcp_x, mcp_y = _xy(lm_list, INDEX_MCP)
    dx, dy = tip_x - mcp_x, tip_y - mcp_y
    if abs(dx) > abs(dy):
        return "RIGHT" if dx > 0 else "LEFT"
    return "DOWN" if dy > 0 else "UP"  # y grows downward


# --- HandTracker (thin MediaPipe wrapper) ----------------------------------
class HandTracker:
    """Wraps mediapipe.solutions.hands and returns a Week-3 style lm_list.

    Keeps the MediaPipe details in one place so games just call .process().
    """

    def __init__(self, max_num_hands=1, detection_confidence=0.7,
                 tracking_confidence=0.6, draw=True):
        if mp is None or cv2 is None:
            raise RuntimeError(
                "MediaPipe/OpenCV not installed. Run: pip install -r requirements.txt"
            )
        self._mp_hands = mp.solutions.hands
        self._draw_utils = mp.solutions.drawing_utils
        self._styles = mp.solutions.drawing_styles
        self.draw = draw
        self.hands = self._mp_hands.Hands(
            max_num_hands=max_num_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )

    def process(self, frame_bgr):
        """Process a BGR frame.

        Returns (lm_list, hand_label). lm_list is None when no hand is found.
        If draw=True, the skeleton is drawn onto frame_bgr in place.
        """
        h, w = frame_bgr.shape[:2]
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        if not results.multi_hand_landmarks:
            return None, None

        hand_landmarks = results.multi_hand_landmarks[0]
        hand_label = results.multi_handedness[0].classification[0].label

        if self.draw:
            self._draw_utils.draw_landmarks(
                frame_bgr, hand_landmarks, self._mp_hands.HAND_CONNECTIONS,
                self._styles.get_default_hand_landmarks_style(),
                self._styles.get_default_hand_connections_style(),
            )

        lm_list = [[idx, int(lm.x * w), int(lm.y * h)]
                   for idx, lm in enumerate(hand_landmarks.landmark)]
        return lm_list, hand_label

    def close(self):
        self.hands.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


if __name__ == "__main__":
    # Tiny smoke test that runs without a camera or MediaPipe: a synthetic
    # "open palm" — all tips well above their PIP joints.
    fake = [[i, 100, 300] for i in range(21)]
    fake[WRIST] = [WRIST, 100, 400]
    fake[MIDDLE_MCP] = [MIDDLE_MCP, 100, 300]
    for tip in (INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP):
        fake[tip][2] = 100  # tips high up
    for pip in PIP_IDS.values():
        fake[pip][2] = 200
    fake[THUMB_TIP] = [THUMB_TIP, 160, 250]
    fake[THUMB_IP] = [THUMB_IP, 130, 260]
    print("Synthetic classify ->", classify(fake, "Right"))
    sys.exit(0)
