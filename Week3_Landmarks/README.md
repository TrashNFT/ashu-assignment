# Week 3 — MediaPipe Hand Landmarks & Visualization

**Goal:** detect a hand in the webcam feed, draw its 21-point skeleton, extract the
landmark coordinates, and classify at least 3 gestures, printing them to the
terminal as the hand shape changes.

## Run it

```bash
python Week3_Landmarks/landmarks.py
```

Press `q` to quit. Change your hand shape and watch both the video overlay and the
terminal.

## The 21 landmarks

MediaPipe returns **21 landmarks per detected hand**, indexed 0–20:

```
0  = wrist
4  = thumb tip          8  = index tip
12 = middle tip         16 = ring tip          20 = pinky tip
```

Finger MCP knuckles sit at 5 (index), 9 (middle), 13 (ring), 17 (pinky). The PIP
joints used for the "finger up" test are at 6, 10, 14, 18.

Coordinates come back **normalised to 0..1**. Multiply x by the frame width and y
by the frame height to get pixels.

## How a finger is "up"

In image space y grows **downward**, so a finger is extended when its **tip is
higher up the image (smaller y) than its PIP joint**:

```python
finger_up = tip.y < pip.y
```

The thumb is sideways, so it's tested on **x** relative to the hand's left/right
label instead of y.

## Gestures recognised this week

| Gesture     | Condition                          |
|-------------|------------------------------------|
| `FIST`      | no fingers up                      |
| `OPEN_PALM` | all five fingers up                |
| `POINT`     | only the index finger up           |

(Week 4 expands this to 5+ gestures in a reusable module.)

## API note

This uses the **legacy `mediapipe.solutions.hands` API** (simplest, best for
Python 3.11 and most tutorials). If you're on a newer Python without it, see the
Week 4 README for the modern Tasks-API path.

## Checkpoint

- [ ] Live feed shows the hand skeleton drawn over your hand.
- [ ] All 21 landmark coordinates are available each frame (see `--print-coords`).
- [ ] The terminal prints at least 3 distinct gestures as you change hand shape.
