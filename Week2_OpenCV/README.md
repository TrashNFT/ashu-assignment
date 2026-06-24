# Week 2 — OpenCV Basics

**Goal:** open the webcam, process frames, draw on them, and measure FPS — the
foundation every later week builds on.

## Run it

```bash
python Week2_OpenCV/webcam_basics.py
```

Controls (focus the video window first):

| Key | Action                                   |
|-----|------------------------------------------|
| `q` | Quit                                     |
| `g` | Toggle grayscale view                    |
| `m` | Toggle mirror (selfie) view              |
| `s` | Save the current frame to `captures/`    |

## What the script demonstrates

1. **Capture** — `cv2.VideoCapture(0)` grabs frames from the default camera.
2. **Frame ops** — mirror flip (`cv2.flip`) and grayscale (`cv2.cvtColor`).
3. **Drawing** — rectangle, circle, line and text overlays (`cv2.rectangle`,
   `cv2.circle`, `cv2.line`, `cv2.putText`).
4. **FPS** — measured from the time delta between frames and drawn each frame.
5. **Clean shutdown** — release the camera and destroy windows.

## Why mirror view?

A webcam image is reversed left-to-right. Flipping it makes on-screen motion match
your real hand, which matters a lot once gestures drive the game in Week 6.

## Checkpoint

- [ ] Live webcam window opens with an FPS readout.
- [ ] Grayscale and mirror toggles work.
- [ ] `s` saves a PNG into `captures/`.
