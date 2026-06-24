# Week 1 — Python & Environment Setup

**Goal:** get a working Python + OpenCV + MediaPipe environment and refresh core
Python (variables, functions, loops, conditionals).

## 1. Install Python 3.11

MediaPipe's beginner-friendly legacy API (`mediapipe.solutions`) is built against
**Python 3.11**. Newer Python versions may not have wheels for the legacy API.

- Download Python 3.11 from <https://www.python.org/downloads/>
- Install [VS Code](https://code.visualstudio.com/) + the official Python extension.

## 2. Create a virtual environment and install deps

From the repository root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Verify everything imports:

```bash
python Week1_Setup/check_setup.py
```

You should see version numbers for OpenCV, MediaPipe, Pygame and NumPy and a final
`✅ Environment looks good`.

## 3. Python basics drill

Run the basics file and read the comments — it covers the four CS50P fundamentals
(variables, functions, loops, conditionals) using examples that show up later in
the project (FPS math, clamping coordinates, classifying a value).

```bash
python Week1_Setup/python_basics.py
```

## Learning resources

- Harvard CS50P — lectures 1–3 (Variables, Functions, Loops, Conditionals)
- Exercism Python track — beginner exercises
- freeCodeCamp: *OpenCV Course - Full Tutorial with Python*

## Checkpoint

- [ ] `check_setup.py` prints all four versions and the success line.
- [ ] You can read and explain every function in `python_basics.py`.
