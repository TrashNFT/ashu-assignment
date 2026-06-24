"""Week 5 — input-agnostic Snake engine.

The engine knows nothing about keyboards or cameras. It consumes *commands*
(UP/DOWN/LEFT/RIGHT/PAUSE/RESUME/NONE) and renders itself. Any input source that
produces those commands can drive it — that's what makes Week 6's gesture swap a
one-liner.

This module is imported by Week 5–8. It can also be run directly for a quick
keyboard demo:

    python Week5_Game/snake_engine.py
"""

import random

import pygame

# --- Commands: the contract between input sources and the engine ------------
UP, DOWN, LEFT, RIGHT = "UP", "DOWN", "LEFT", "RIGHT"
PAUSE, RESUME, NONE = "PAUSE", "RESUME", "NONE"

# Map a direction command to a (dx, dy) grid step.
_VEC = {UP: (0, -1), DOWN: (0, 1), LEFT: (-1, 0), RIGHT: (1, 0)}
_OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}

# Colours (R, G, B).
BG = (18, 18, 24)
GRID = (30, 30, 40)
SNAKE_HEAD = (80, 220, 120)
SNAKE_BODY = (60, 180, 100)
FOOD = (235, 90, 90)
TEXT = (230, 230, 235)
DIM = (140, 140, 150)


class SnakeGame:
    """Grid-based Snake. Update once per tick with a direction; render anytime."""

    def __init__(self, cols=24, rows=18, cell=24):
        self.cols = cols
        self.rows = rows
        self.cell = cell
        self.width = cols * cell
        self.height = rows * cell
        self.reset()

    def reset(self):
        cx, cy = self.cols // 2, self.rows // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = RIGHT
        self.pending = RIGHT
        self.food = self._spawn_food()
        self.score = 0
        self.alive = True
        self.paused = False

    def _spawn_food(self):
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in getattr(self, "snake", [])]
        return random.choice(free) if free else None

    # --- Command handling --------------------------------------------------
    def handle_command(self, command):
        """Apply a command. Direction changes are buffered until the next tick
        so two quick inputs in one tick can't fold the snake on itself."""
        if command in (UP, DOWN, LEFT, RIGHT):
            if not self.paused and command != _OPPOSITE.get(self.direction):
                self.pending = command
        elif command == PAUSE:
            self.paused = True
        elif command == RESUME:
            self.paused = False

    # --- Simulation --------------------------------------------------------
    def tick(self):
        """Advance one step. Returns False if the snake died this tick."""
        if not self.alive or self.paused:
            return self.alive

        self.direction = self.pending
        dx, dy = _VEC[self.direction]
        hx, hy = self.snake[0]
        new_head = (hx + dx, hy + dy)

        # Wall or self collision ends the game.
        if (not 0 <= new_head[0] < self.cols
                or not 0 <= new_head[1] < self.rows
                or new_head in self.snake):
            self.alive = False
            return False

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.food = self._spawn_food()
        else:
            self.snake.pop()  # move: drop the tail unless we ate
        return True

    def speed_ms(self):
        """Tick interval in ms; speeds up gently as the score grows."""
        return max(70, 150 - self.score * 4)

    # --- Rendering ---------------------------------------------------------
    def draw(self, surface, origin=(0, 0)):
        ox, oy = origin
        pygame.draw.rect(surface, BG, (ox, oy, self.width, self.height))

        for x in range(self.cols):
            pygame.draw.line(surface, GRID, (ox + x * self.cell, oy),
                             (ox + x * self.cell, oy + self.height))
        for y in range(self.rows):
            pygame.draw.line(surface, GRID, (ox, oy + y * self.cell),
                             (ox + self.width, oy + y * self.cell))

        if self.food:
            self._cell(surface, self.food, FOOD, origin, pad=4, radius=8)
        for i, seg in enumerate(self.snake):
            self._cell(surface, seg, SNAKE_HEAD if i == 0 else SNAKE_BODY,
                       origin, pad=2, radius=6)

    def _cell(self, surface, pos, color, origin, pad=2, radius=6):
        ox, oy = origin
        x, y = pos
        rect = pygame.Rect(ox + x * self.cell + pad, oy + y * self.cell + pad,
                           self.cell - 2 * pad, self.cell - 2 * pad)
        pygame.draw.rect(surface, color, rect, border_radius=radius)


# --- Standalone keyboard demo ---------------------------------------------
def _run_keyboard_demo():
    pygame.init()
    game = SnakeGame()
    screen = pygame.display.set_mode((game.width, game.height + 40))
    pygame.display.set_caption("Snake engine demo (keyboard)")
    font = pygame.font.SysFont("consolas", 20)
    clock = pygame.time.Clock()

    key_to_cmd = {
        pygame.K_UP: UP, pygame.K_w: UP,
        pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
        pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
        pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
    }

    accumulated = 0
    running = True
    while running:
        dt = clock.tick(60)
        accumulated += dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_p:
                    game.handle_command(RESUME if game.paused else PAUSE)
                elif event.key == pygame.K_r and not game.alive:
                    game.reset()
                elif event.key in key_to_cmd:
                    game.handle_command(key_to_cmd[event.key])

        if accumulated >= game.speed_ms():
            accumulated = 0
            game.tick()

        screen.fill(BG)
        game.draw(screen)
        status = (f"Score {game.score}" if game.alive
                  else f"GAME OVER  score {game.score} — R to restart")
        screen.blit(font.render(status, True, TEXT), (10, game.height + 10))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    _run_keyboard_demo()
