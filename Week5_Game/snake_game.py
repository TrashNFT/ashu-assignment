"""Week 5 — Snake with a keyboard input source.

Demonstrates the input abstraction: `KeyboardInput.poll()` returns a command,
and the engine consumes it. Week 6 swaps in a `GestureInput` with the same
interface and the engine is untouched.

    python Week5_Game/snake_game.py

Controls: arrows / WASD to steer, P pause, R restart, Esc/Q quit.
"""

import os
import sys

import pygame

sys.path.insert(0, os.path.dirname(__file__))
from snake_engine import (  # noqa: E402
    SnakeGame, UP, DOWN, LEFT, RIGHT, PAUSE, RESUME, NONE, BG, TEXT, DIM,
)


class KeyboardInput:
    """Input source: maps key events to engine commands."""

    KEY_TO_CMD = {
        pygame.K_UP: UP, pygame.K_w: UP,
        pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
        pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
        pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
    }

    def poll(self, events):
        """Return the most recent direction command from this frame's events."""
        command = NONE
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in self.KEY_TO_CMD:
                command = self.KEY_TO_CMD[event.key]
        return command


def main():
    pygame.init()
    game = SnakeGame()
    hud_h = 44
    screen = pygame.display.set_mode((game.width, game.height + hud_h))
    pygame.display.set_caption("Week 5 - Snake (keyboard)")
    font = pygame.font.SysFont("consolas", 20)
    small = pygame.font.SysFont("consolas", 14)
    clock = pygame.time.Clock()
    source = KeyboardInput()

    accumulated = 0
    running = True
    while running:
        dt = clock.tick(60)
        accumulated += dt
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_p:
                    game.handle_command(RESUME if game.paused else PAUSE)
                elif event.key == pygame.K_r and not game.alive:
                    game.reset()

        # Feed the engine a command from the (swappable) input source.
        game.handle_command(source.poll(events))

        if accumulated >= game.speed_ms():
            accumulated = 0
            game.tick()

        screen.fill(BG)
        game.draw(screen)
        status = f"Score {game.score}"
        if game.paused:
            status += "  [PAUSED]"
        if not game.alive:
            status = f"GAME OVER  score {game.score}"
        screen.blit(font.render(status, True, TEXT), (10, game.height + 8))
        screen.blit(small.render("arrows/WASD  P pause  R restart  Q quit",
                                 True, DIM), (10, game.height + 28))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
