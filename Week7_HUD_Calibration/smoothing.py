"""Week 7 — signal smoothing & calibration helpers.

Raw frame-by-frame gesture classification is noisy. `GestureSmoother` turns that
noisy stream into stable commands using a sliding-window majority vote plus a
debounce so a single held gesture doesn't spam repeated turns.

`Calibrator` runs a short "hold open palm" routine to confirm detection works and
to capture a baseline hand scale before play begins.
"""

from collections import Counter, deque


class GestureSmoother:
    """Majority vote over a sliding window of recent gestures.

    update(raw) returns the *stable* gesture for this frame (or "NO_HAND" until a
    gesture wins the window). `just_changed` is True only on the frame a new
    stable gesture first appears — use it to debounce one-shot actions.
    """

    def __init__(self, window=5, min_votes=3):
        self.window = window
        self.min_votes = min_votes
        self.history = deque(maxlen=window)
        self.stable = "NO_HAND"
        self.just_changed = False

    def update(self, raw_gesture):
        self.history.append(raw_gesture)
        gesture, count = Counter(self.history).most_common(1)[0]

        self.just_changed = False
        if count >= self.min_votes and gesture != self.stable:
            self.stable = gesture
            self.just_changed = True
        return self.stable

    def reset(self):
        self.history.clear()
        self.stable = "NO_HAND"
        self.just_changed = False


class Calibrator:
    """Tracks progress of a 'hold OPEN_PALM' calibration over consecutive frames.

    Call update(gesture, hand_scale) each frame while calibrating. When `done`
    becomes True, `baseline_scale` holds the averaged hand scale.
    """

    def __init__(self, frames_required=20):
        self.frames_required = frames_required
        self.reset()

    def reset(self):
        self.progress = 0
        self.done = False
        self._scales = []
        self.baseline_scale = None

    def update(self, gesture, hand_scale):
        if self.done:
            return
        if gesture == "OPEN_PALM" and hand_scale:
            self.progress += 1
            self._scales.append(hand_scale)
        else:
            # Decay so a brief dropout doesn't reset all progress instantly.
            self.progress = max(0, self.progress - 1)

        if self.progress >= self.frames_required:
            self.done = True
            self.baseline_scale = sum(self._scales) / len(self._scales)

    @property
    def fraction(self):
        return min(1.0, self.progress / self.frames_required)
