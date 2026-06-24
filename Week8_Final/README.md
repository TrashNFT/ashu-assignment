# Week 8 — Polish, Demo & Final Submission

**Goal:** the finished, polished gesture-controlled arcade game in a single window,
plus everything needed to demo and submit.

## Files

- `main.py` — the complete game. The webcam preview is embedded **inside** the
  Pygame window (no second OpenCV window), with a menu, calibration, live HUD and a
  game-over screen.

## Run it

```bash
python Week8_Final/main.py
```

### Flow

1. **Menu** — show an OPEN_PALM (or press Space) to start.
2. **Calibrate** — hold an OPEN_PALM until the bar fills.
3. **Play** — point to steer, FIST to pause, OPEN_PALM to resume.
4. **Game over** — show OPEN_PALM (or press R) to play again.

### Keys (fallback / accessibility)

| Key        | Action            |
|------------|-------------------|
| Space      | Start / confirm   |
| Arrows/WASD| Steer (keyboard)  |
| P          | Pause / resume    |
| R          | Restart           |
| C          | Recalibrate       |
| Q / Esc    | Quit              |

## What "polish" adds over Week 7

- **One window:** the camera is rendered as a panel beside the board, so the demo
  is a single capture.
- **Game states:** menu → calibrate → play → game over, each with its own screen.
- **Both controllers live at once:** keyboard works alongside gestures, which makes
  recording a demo and debugging far easier.
- **Smoothing + calibration** carried over from Week 7 for stable control.

## Recording the demo video

1. Start `main.py`, get into good lighting, plain background behind your hand.
2. Screen-record the single game window (QuickTime on macOS, OBS anywhere).
3. Show each gesture, eat a few foods, trigger a pause, then a game over.
4. Keep it ~60–90s. Mention the pipeline:
   *webcam → MediaPipe landmarks → gesture classification → game command.*

## Final submission checklist

- [ ] `pip install -r requirements.txt` works on a clean env (Python 3.11).
- [ ] `python Week8_Final/main.py` runs and is fully playable by hand.
- [ ] All earlier weeks run (`Week2`…`Week7`).
- [ ] Demo video recorded.
- [ ] README updated with your name and any notes.
