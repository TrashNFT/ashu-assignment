# Gesture Controlled Arcade Game

A real-time **gesture-controlled Snake** game. You play it with your bare hand in
front of a webcam — no keyboard needed. Point your hand up / down / left / right
and the snake follows.

```
Webcam feed → Hand detection → Landmark extraction → Gesture classification → Game command → Game response
```

This repository follows the 8-week Seasons of Code project
[SOC-26-ID-40](https://github.com/ManasiR701/SOC-26-ID-40-Gesture-Controlled-Arcade-Game).
Each week is a self-contained, runnable deliverable that builds toward the final
game in `Week8_Final/`.

## Tech stack

| Tool      | Purpose                                          |
|-----------|--------------------------------------------------|
| OpenCV    | Webcam feed, frame processing, drawing           |
| MediaPipe | Hand landmark detection (21 points per hand)     |
| Pygame    | Arcade game engine                               |
| Python    | Core implementation language                     |

## Project layout

| Week | Folder                   | Deliverable                                            |
|------|--------------------------|-------------------------------------------------------|
| 1    | `Week1_Setup/`           | Environment + Python basics drills                    |
| 2    | `Week2_OpenCV/`          | Webcam capture, frame ops, drawing, FPS               |
| 3    | `Week3_Landmarks/`       | 21 hand landmarks + 3 gestures (`landmarks.py`)       |
| 4    | `Week4_GestureModule/`   | Reusable `gestures.py` with 5+ gestures               |
| 5    | `Week5_Game/`            | Keyboard Snake with a clean input layer               |
| 6    | `Week6_Integration/`     | Gestures wired into the game                           |
| 7    | `Week7_HUD_Calibration/` | HUD, calibration, signal smoothing                    |
| 8    | `Week8_Final/`           | Polished final game (`main.py`)                       |

## Quick start

> **Python version matters.** MediaPipe's friendly legacy API (`mediapipe.solutions`)
> targets **Python 3.11**. On 3.12+ the legacy solutions API may be unavailable.
> If you only have a newer Python, the code falls back to the modern Tasks API
> where possible, but 3.11 is strongly recommended.

```bash
# 1. Create a virtual environment (Python 3.11 recommended)
python3.11 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Play the final game
python Week8_Final/main.py
```

### Running individual weeks

```bash
python Week2_OpenCV/webcam_basics.py        # press q to quit
python Week3_Landmarks/landmarks.py         # watch the terminal for gestures
python Week4_GestureModule/test_gestures.py # live gesture readout
python Week5_Game/snake_game.py             # arrow keys / WASD
python Week6_Integration/gesture_snake.py   # play with your hand
python Week7_HUD_Calibration/gesture_snake_hud.py
python Week8_Final/main.py
```

## How to play (gesture controls)

| Gesture                 | Action            |
|-------------------------|-------------------|
| ☝️ Point UP             | Move up           |
| 👇 Point DOWN           | Move down         |
| 👈 Point LEFT           | Move left         |
| 👉 Point RIGHT          | Move right        |
| ✊ FIST                  | Pause             |
| 🖐️ OPEN_PALM            | Resume / start    |

The snake can't reverse directly into itself — opposite commands are ignored,
just like classic Snake.

## Progress, challenges & milestones

> A detailed write-up (and a short version for the submission form) is in
> [`SUBMISSION.md`](SUBMISSION.md).

**Progress:** all 8 weeks are implemented as runnable deliverables, completing the
full pipeline from webcam capture to a hand-controlled game.

**Challenges faced & how I solved them:**

- *Gestures broke at different hand distances* — pixel distances scale with
  camera proximity. Fixed by **normalising distances by hand scale**
  (wrist → middle-knuckle), making them distance-invariant.
- *Thumb detection* — the sideways thumb fails the "tip above joint" test used for
  other fingers. Fixed with a **handedness-aware x-axis test**.
- *Jittery control* — one bad frame could flip the snake. Fixed with a
  **majority-vote smoother + debounce** (Week 7).
- *Coupling the game to the controller* — solved with an **input abstraction** so
  gestures replaced the keyboard without changing the game engine.
- *MediaPipe API / Python version* — pinned versions and added a setup checker.

**Milestones achieved:** environment ✅ · live webcam + FPS ✅ · 21 landmarks ✅ ·
6-gesture distance-invariant module ✅ · playable Snake with swappable input ✅ ·
gesture-controlled game ✅ · smoothing + calibration + HUD ✅ · polished final game ✅

## Credits

Project structure from SOC-26-ID-40 (Mentor: Sreshtha Lahiri, Co-Mentor: Manasi
Rudsamudra). Implementation in this repo written week-by-week as the assignment
deliverables.
