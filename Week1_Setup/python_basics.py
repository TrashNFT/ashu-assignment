"""Week 1 — Python fundamentals drill.

Four CS50P fundamentals (variables, functions, loops, conditionals) shown with
examples that reappear later in this project, so the practice is not throwaway:

  * variables       -> frame dimensions
  * functions       -> reusable helpers (clamp, fps)
  * loops           -> iterating over hand landmarks
  * conditionals    -> classifying a value (the heart of gesture logic)

Run it: `python Week1_Setup/python_basics.py`
"""


# --- Variables -------------------------------------------------------------
FRAME_WIDTH = 640
FRAME_HEIGHT = 480


# --- Functions -------------------------------------------------------------
def to_pixels(norm_x, norm_y, width=FRAME_WIDTH, height=FRAME_HEIGHT):
    """Convert MediaPipe's normalised (0..1) coords to pixel coords.

    This exact conversion is used in Week 3 when reading landmarks.
    """
    return int(norm_x * width), int(norm_y * height)


def clamp(value, low, high):
    """Keep a value inside [low, high]. Used to keep the snake on screen."""
    return max(low, min(value, high))


def fps_from_times(time_per_frame_seconds):
    """Frames per second from the seconds-per-frame. Guards divide-by-zero."""
    if time_per_frame_seconds <= 0:
        return 0.0
    return 1.0 / time_per_frame_seconds


# --- Loops -----------------------------------------------------------------
def describe_landmarks(landmarks):
    """Loop over a list of (x, y) landmarks and pretty-print each one."""
    for index, (x, y) in enumerate(landmarks):
        print(f"    landmark {index:>2}: x={x:.2f}, y={y:.2f}")


# --- Conditionals ----------------------------------------------------------
def classify_height(norm_y):
    """A tiny taste of gesture logic: classify a normalised y-coordinate.

    Remember: in image coordinates y grows *downward*, so small y = high up.
    """
    if norm_y < 0.33:
        return "TOP"
    elif norm_y < 0.66:
        return "MIDDLE"
    else:
        return "BOTTOM"


def main():
    print("Variables -> frame is", FRAME_WIDTH, "x", FRAME_HEIGHT)

    print("\nFunctions -> normalised (0.5, 0.5) maps to pixel", to_pixels(0.5, 0.5))
    print("Functions -> clamp(700, 0, 639) =", clamp(700, 0, FRAME_WIDTH - 1))
    print(f"Functions -> 0.016 s/frame ≈ {fps_from_times(0.016):.1f} FPS")

    print("\nLoops -> describing 3 fake landmarks:")
    describe_landmarks([(0.10, 0.20), (0.55, 0.50), (0.90, 0.80)])

    print("\nConditionals -> classify_height():")
    for y in (0.1, 0.5, 0.9):
        print(f"    y={y} -> {classify_height(y)}")

    print("\n✅ If this all printed, your Python fundamentals are wired up.")


if __name__ == "__main__":
    main()
