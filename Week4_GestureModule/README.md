# Week 4 — Gesture Logic & the Gesture Module

**Goal:** turn the hardcoded Week 3 checks into a clean, reusable `gestures.py`
that classifies **5+ gestures** using coordinate geometry and works reliably at
varying hand distances.

## Files

- `gestures.py` — `classify(lm_list, hand_label)` plus a `HandTracker` helper.
- `test_gestures.py` — webcam harness that shows the live gesture and which
  fingers are up.

## Run it

```bash
python Week4_GestureModule/test_gestures.py
```

Press `q` to quit.

## The three geometry tools

1. **Finger elevation** — tip above its PIP joint ⇒ finger extended.
2. **Euclidean distance** — straight-line distance between two landmarks
   (e.g. thumb-tip ↔ index-tip for the OK sign).
3. **Relative position** — directional relationships (tip left/right/above/below
   another point), used for thumb and pointing direction.

## Why normalise by hand scale

> Raw pixel distance changes with how close your hand is to the camera.

A distance that means "fingers touching" up close looks huge when your hand is
near the lens and tiny when it's far away. The fix: divide every distance by a
**reference length that scales with the hand** — here, the wrist → middle-finger
MCP distance. The resulting *ratio* stays roughly constant regardless of how close
your hand is, so thresholds like the OK-sign pinch work at any distance.

```python
ref = distance(wrist, middle_mcp)
pinch_ratio = distance(thumb_tip, index_tip) / ref   # scale-invariant
```

## Gestures recognised

| Gesture     | Idea                                            |
|-------------|-------------------------------------------------|
| `FIST`      | no fingers up                                   |
| `OPEN_PALM` | all five fingers up                             |
| `POINT`     | index up, others down                           |
| `PEACE`     | index + middle up, ring + pinky down            |
| `THUMB`     | thumb up, all other fingers down                |
| `OK`        | thumb-tip & index-tip pinched (distance ratio)  |

That's 6 gestures, comfortably over the "5+" requirement.

## Using it from later weeks

`gestures.py` is import-stable on purpose — Week 6 imports it directly:

```python
from gestures import HandTracker, classify
```

## Checkpoint

- [ ] `classify(lm_list, hand_label)` returns all 6 gestures.
- [ ] Gestures stay correct whether your hand is near or far from the camera.
- [ ] `test_gestures.py` shows the live gesture overlaid on the webcam feed.
