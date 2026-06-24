"""Week 6 — Snake driven by hand gestures.

Same game loop as Week 5, but the input source is GestureInput instead of
KeyboardInput. The Snake engine is imported unchanged — proof that the Week 5
input abstraction paid off.

    python Week6_Integration/gesture_snake.py

Game window: Q/Esc quit, R restart. Camera window: q quit.
"""

import os
import sys

import pygame

_HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(_HERE, "..", "Week5_Game"))
sys.path.insert(0, _HERE)

from snake_engine import SnakeGame, PAUSE, RESUME, BG, TEXT, DIM  # noqa: E402
from gesture_input import GestureInput  # noqa: E402


def main():
    pygame.init()
    game = SnakeGame()
    hud_h = 44
    screen = pygame.display.set_mode((game.width, game.height + hud_h))
    pygame.display.set_caption("Week 6 - Gesture Snake")
    font = pygame.font.SysFont("consolas", 20)
    small = pygame.font.SysFont("consolas", 14)
    clock = pygame.time.Clock()

    try:
        source = GestureInput(show_window=True)
    except RuntimeError as exc:
        print(f"❌ {exc}")
        pygame.quit()
        return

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
                elif event.key == pygame.K_r and not game.alive:
                    game.reset()

        # The hand is the controller.
        game.handle_command(source.poll())

        if accumulated >= game.speed_ms():
            accumulated = 0
            game.tick()

        screen.fill(BG)
        game.draw(screen)
        status = f"Score {game.score}   gesture: {source.last_gesture}"
        if game.paused:
            status += "  [PAUSED]"
        if not game.alive:
            status = f"GAME OVER  score {game.score}  (R to restart)"
        screen.blit(font.render(status, True, TEXT), (10, game.height + 8))
        screen.blit(small.render("point to steer  fist=pause  palm=resume",
                                 True, DIM), (10, game.height + 28))
        pygame.display.flip()

    source.close()
    pygame.quit()


if __name__ == "__main__":
    main()
