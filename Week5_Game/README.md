# Week 5 — The Game & Its Input Structure

**Goal:** understand the arcade game and build it with a **clean input layer**, so
that swapping the keyboard for gestures in Week 6 changes *one line*, not the
whole game.

## Files

- `snake_engine.py` — the game logic and rendering, completely input-agnostic.
- `snake_game.py` — runs the engine with a **keyboard** input source.

## Run it

```bash
python Week5_Game/snake_game.py
```

Controls: **arrow keys** or **WASD** to steer, `P` to pause, `R` to restart after
game over, `Esc`/`Q` to quit.

## The key design idea: separate input from game

The engine never reads the keyboard or the camera. It only consumes a
**command** — one of:

```
UP, DOWN, LEFT, RIGHT, PAUSE, RESUME, NONE
```

An *input source* is any object with a `poll()` method that returns one of those
commands each frame:

```python
class InputSource:
    def poll(self, events) -> str: ...
```

Week 5 provides `KeyboardInput`. Week 6 provides a `GestureInput` with the same
`poll()` signature — and the engine doesn't change at all. This is the
[strategy pattern](https://en.wikipedia.org/wiki/Strategy_pattern): the game
depends on the *interface*, not the concrete input device.

## Game rules

- The snake moves on a grid at a fixed tick rate.
- Eating food grows the snake and increases the score + speed slightly.
- Running into a wall or yourself ends the game.
- A direct reverse (e.g. LEFT while moving RIGHT) is ignored.

## Checkpoint

- [ ] Snake plays smoothly with keyboard.
- [ ] Food, growth, scoring, game-over and restart all work.
- [ ] You can explain why the engine takes a *command* rather than a *key*.
