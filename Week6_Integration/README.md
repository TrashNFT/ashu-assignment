# Week 6 — Integrating Gestures into the Game

**Goal:** drive the Week 5 Snake engine with the Week 4 gesture module instead of
the keyboard. Thanks to the input abstraction, the engine itself is unchanged — we
only add a new input source.

## Files

- `gesture_input.py` — a `GestureInput` source with the same `poll()` interface
  as Week 5's `KeyboardInput`. It reads the webcam, classifies the gesture, and
  maps it to an engine command.
- `gesture_snake.py` — runs the Snake engine with `GestureInput`.

## Run it

```bash
python Week6_Integration/gesture_snake.py
```

Two windows open: the **game** (Pygame) and the **camera** (OpenCV) so you can see
what your hand is doing. Click the game window, then play with your hand:

| Gesture        | Command |
|----------------|---------|
| ☝️ POINT UP    | UP      |
| 👇 POINT DOWN  | DOWN    |
| 👈 POINT LEFT  | LEFT    |
| 👉 POINT RIGHT | RIGHT   |
| ✊ FIST         | PAUSE   |
| 🖐️ OPEN_PALM   | RESUME  |

`Q`/`Esc` (game window) or `q` (camera window) quits. `R` restarts after game over.

## How direction is read

A pointing hand is mapped to a direction by the **index-finger vector** (MCP → tip)
via `pointing_direction()` from the Week 4 module. The dominant axis wins, so a
roughly-up point becomes `UP`, etc.

## Cross-module reuse

This week imports straight from earlier weeks — no copy-paste:

```python
from gestures import HandTracker, classify, pointing_direction   # Week 4
from snake_engine import SnakeGame, UP, DOWN, ...                 # Week 5
```

The raw feed is jittery (a single misread frame can flip the direction). Week 7
adds smoothing, debouncing and a calibration step to make it feel solid — so some
twitchiness here is expected and gets fixed next week.

## Checkpoint

- [ ] The snake responds to your hand in real time.
- [ ] FIST pauses, OPEN_PALM resumes.
- [ ] You did **not** modify `snake_engine.py` to make this work.
