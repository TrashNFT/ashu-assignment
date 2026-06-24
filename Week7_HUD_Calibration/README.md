# Week 7 — HUD, Calibration & Signal Smoothing

**Goal:** make gesture control feel solid. Raw per-frame classification is jittery
— one bad frame can flip the snake. This week adds three things:

1. **Signal smoothing / debouncing** so a gesture must be *stable* before it
   counts as a command.
2. **Calibration** so the system learns your hand and lighting before play starts.
3. A proper **on-screen HUD** showing gesture, command, FPS, confidence and score.

## Files

- `smoothing.py` — `GestureSmoother` (majority vote over a sliding window) and a
  small calibration routine.
- `gesture_snake_hud.py` — the Week 6 game plus smoothing, calibration and HUD.

## Run it

```bash
python Week7_HUD_Calibration/gesture_snake_hud.py
```

On launch you get a short **calibration**: hold an OPEN_PALM in frame until the bar
fills. This samples your hand scale and confirms detection is working before the
game starts. Press `c` to recalibrate at any time.

## Smoothing: majority vote over a window

Instead of trusting one frame, we keep the last *N* classifications and only emit a
command when one gesture wins a majority of the window. Two further guards:

- **Debounce:** the same direction won't re-fire until the gesture changes and
  comes back (prevents one long point spamming turns).
- **Min confidence:** frames where MediaPipe isn't confident are ignored.

```python
smoother = GestureSmoother(window=5, min_votes=3)
stable = smoother.update(raw_gesture)   # returns a gesture only when stable
```

Tune `window` up for stability, down for responsiveness.

## Calibration: why

`gestures.py` already normalises distances by hand scale, but calibration:

- verifies the camera + detection work *before* you start losing a game,
- captures a baseline hand scale so thresholds (like the OK pinch) can adapt,
- gives the player a moment to position their hand in frame.

## Checkpoint

- [ ] Calibration screen appears and completes on an open palm.
- [ ] Control is noticeably steadier than Week 6 (fewer accidental turns).
- [ ] HUD shows gesture, command, FPS and score live.
