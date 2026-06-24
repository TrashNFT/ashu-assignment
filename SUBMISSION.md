# Submission — Gesture Controlled Arcade Game (SOC-26-ID-40)

This document is written to match the Google form: **what I have done so far,
challenges faced, and key milestones achieved.** A short version to paste into the
form is at the bottom.

---

## What I have done so far

I built the project **week by week** as a set of self-contained, runnable
deliverables, following the official 8-week plan. Each week lives in its own
folder and can be run on its own.

- **Week 1 — Setup & Python basics:** set up the Python 3.11 environment with
  OpenCV, MediaPipe and Pygame. Wrote `check_setup.py` to verify the install and
  `python_basics.py` to revise the CS50P fundamentals (variables, functions,
  loops, conditionals) using project-relevant examples.
- **Week 2 — OpenCV basics:** `webcam_basics.py` opens the webcam, processes
  frames (mirror flip, grayscale), draws overlays, and shows a live FPS counter.
- **Week 3 — Hand landmarks:** `landmarks.py` uses MediaPipe to detect the hand,
  draw the 21-point skeleton, extract every landmark's pixel coordinates, and
  classify 3 gestures (FIST, OPEN_PALM, POINT) printed to the terminal.
- **Week 4 — Gesture module:** refactored the hardcoded logic into a reusable
  `gestures.py` with `classify(lm_list, hand_label)` recognising **6 gestures**
  (FIST, OPEN_PALM, POINT, PEACE, THUMB, OK). Distances are **normalised by hand
  scale** so gestures work whether the hand is near or far from the camera.
  `test_gestures.py` is a live test harness.
- **Week 5 — The game:** built a grid-based Snake in Pygame with a **clean input
  abstraction** — the engine (`snake_engine.py`) consumes generic *commands*, not
  key presses, so the controller can be swapped later. `snake_game.py` plays it
  with the keyboard.
- **Week 6 — Integration:** wired the gesture module into the game with a
  `GestureInput` source that has the same interface as the keyboard input — the
  snake is now controlled by hand, **without changing the game engine**.
- **Week 7 — HUD, calibration & smoothing:** added a sliding-window majority vote
  (`smoothing.py`) to debounce jittery detections, a "hold open palm" calibration
  step, and an on-screen HUD.
- **Week 8 — Final polish:** `main.py` is the finished game in a single window
  with the camera preview embedded next to the board, a menu → calibrate → play →
  game-over flow, and both gesture and keyboard control.

**Pipeline implemented end to end:**
`webcam → MediaPipe hand landmarks → gesture classification → game command → game response.`

## Challenges faced

1. **Scale-dependent gestures.** Raw pixel distances between landmarks change with
   how close the hand is to the camera, so distance-based gestures (like the OK
   pinch) broke at different distances. **Fix:** normalise every distance by the
   wrist → middle-knuckle length, turning it into a scale-invariant ratio.
2. **Thumb detection.** The simple "tip above joint" test works for four fingers
   but not the sideways thumb. **Fix:** test the thumb on the x-axis, with the
   direction depending on whether MediaPipe reports a Left or Right hand.
3. **Jittery control.** A single misclassified frame could flip the snake's
   direction. **Fix:** a majority-vote smoother over the last N frames plus a
   debounce so one held gesture doesn't spam repeated commands.
4. **Keeping the game decoupled from the controller.** I wanted to add gestures
   without rewriting the game. **Fix:** the engine consumes commands through an
   input-source interface, so the gesture controller dropped in as a one-line
   swap.
5. **MediaPipe API / Python version.** MediaPipe has two different APIs and the
   simpler legacy `solutions` API targets Python 3.11. **Fix:** pinned versions in
   `requirements.txt` and added a setup checker that warns on the wrong version.

## Key milestones achieved

- ✅ Working environment + verified install.
- ✅ Live webcam pipeline with FPS.
- ✅ 21 hand landmarks extracted and visualised.
- ✅ Reusable gesture module recognising 6 gestures, distance-invariant.
- ✅ Playable Snake game with a swappable input layer.
- ✅ Snake fully controllable by hand gestures.
- ✅ Smoothing + calibration + HUD for stable, usable control.
- ✅ Polished single-window final game.

## How to run

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python Week8_Final/main.py        # the final game
```

(See the top-level `README.md` and each week's README for details.)

---

## Short version for the Google form

> So far I have completed the full 8-week pipeline for the gesture-controlled
> arcade game: webcam capture (OpenCV), 21-point hand landmark detection
> (MediaPipe), a reusable gesture-classification module recognising 6 gestures
> (normalised by hand scale so it works at any distance), a Snake game with a
> swappable input layer, and full gesture control with smoothing, calibration and
> an on-screen HUD. The code is organised week-by-week in my GitHub repo, each
> week runnable on its own, ending in a polished single-window game (`Week8_Final/main.py`).
>
> **Main challenges:** distance-dependent gesture distances (fixed by normalising
> by hand scale), sideways-thumb detection (fixed with a handedness-aware x-axis
> test), and jittery frame-by-frame control (fixed with a majority-vote smoother +
> debounce).
>
> **Milestones:** working CV pipeline → landmark extraction → 6-gesture module →
> playable game → gesture integration → smoothing/calibration/HUD → polished final
> game.
