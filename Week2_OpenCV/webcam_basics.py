"""Week 2 — OpenCV webcam basics.

Capture frames, transform them, draw overlays, and show a live FPS counter.
This is the camera/render skeleton reused in every later week.

    python Week2_OpenCV/webcam_basics.py

Keys: q=quit  g=grayscale  m=mirror  s=save frame
"""

import os
import time

import cv2

CAPTURE_DIR = os.path.join(os.path.dirname(__file__), "..", "captures")


def draw_overlays(frame, fps, grayscale, mirror):
    """Draw an HUD: a status box, FPS, mode flags and a little crosshair."""
    h, w = frame.shape[:2]

    # Semi-transparent status bar across the top.
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 40), (0, 0, 0), thickness=-1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

    cv2.putText(frame, f"FPS: {fps:5.1f}", (10, 27),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    modes = f"gray:{'on' if grayscale else 'off'}  mirror:{'on' if mirror else 'off'}"
    cv2.putText(frame, modes, (150, 27),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    cv2.putText(frame, "q quit  g gray  m mirror  s save", (10, h - 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)

    # Center crosshair (drawing primitives demo).
    cx, cy = w // 2, h // 2
    cv2.line(frame, (cx - 15, cy), (cx + 15, cy), (0, 200, 255), 1)
    cv2.line(frame, (cx, cy - 15), (cx, cy + 15), (0, 200, 255), 1)
    cv2.circle(frame, (cx, cy), 20, (0, 200, 255), 1)
    return frame


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open webcam. Is another app using it?")
        return 1

    grayscale = False
    mirror = True
    prev_time = time.time()
    fps = 0.0

    print("Webcam open. Focus the window and press q to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            print("❌ Failed to read a frame; stopping.")
            break

        if mirror:
            frame = cv2.flip(frame, 1)

        if grayscale:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            # Convert back to BGR so we can still draw coloured overlays.
            frame = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

        # FPS from the time delta between frames.
        now = time.time()
        dt = now - prev_time
        prev_time = now
        if dt > 0:
            fps = 0.9 * fps + 0.1 * (1.0 / dt)  # smoothed a little

        frame = draw_overlays(frame, fps, grayscale, mirror)
        cv2.imshow("Week 2 - OpenCV basics", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("g"):
            grayscale = not grayscale
        elif key == ord("m"):
            mirror = not mirror
        elif key == ord("s"):
            os.makedirs(CAPTURE_DIR, exist_ok=True)
            path = os.path.join(CAPTURE_DIR, f"frame_{int(now)}.png")
            cv2.imwrite(path, frame)
            print(f"💾 saved {path}")

    cap.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
