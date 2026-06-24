"""Week 7 — Gesture Snake with calibration, smoothing and a HUD.

Builds on Week 6 but:
  * runs a short OPEN_PALM calibration before play,
  * smooths the noisy gesture stream into stable commands,
  * draws a rich HUD (gesture, command, FPS, score, calibration).

    python Week7_HUD_Calibration/gesture_snake_hud.py

Game window: Q/Esc quit, R restart, C recalibrate. Camera window: q quit.
"""

import os
import sys
import time

import cv2
import pygame

_HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(_HERE, "..", "Week4_GestureModule"))
sys.path.insert(0, os.path.join(_HERE, "..", "Week5_Game"))
sys.path.insert(0, _HERE)

from gestures import HandTracker, classify, pointing_direction, hand_scale  # noqa: E402
from snake_engine import (  # noqa: E402
    SnakeGame, UP, DOWN, LEFT, RIGHT, PAUSE, RESUME, NONE, BG, TEXT, DIM,
)
from smoothing import GestureSmoother, Calibrator  # noqa: E402

_DIR_TO_CMD = {"UP": UP, "DOWN": DOWN, "LEFT": LEFT, "RIGHT": RIGHT}


def gesture_to_command(gesture, lm_list):
    if gesture == "POINT":
        return _DIR_TO_CMD.get(pointing_direction(lm_list), NONE)
    if gesture == "FIST":
        return PAUSE
    if gesture == "OPEN_PALM":
        return RESUME
    return NONE


def draw_hud(screen, fonts, game, gesture, command, fps, calibrating, frac):
    font, small = fonts
    y0 = game.height
    pygame.draw.rect(screen, (12, 12, 18), (0, y0, game.width, 64))

    if calibrating:
        msg = "CALIBRATING — hold an OPEN PALM in view"
        screen.blit(font.render(msg, True, (250, 200, 90)), (10, y0 + 8))
        bar_w = game.width - 20
        pygame.draw.rect(screen, (40, 40, 50), (10, y0 + 38, bar_w, 14),
                         border_radius=7)
        pygame.draw.rect(screen, (250, 200, 90),
                         (10, y0 + 38, int(bar_w * frac), 14), border_radius=7)
        return

    status = f"Score {game.score}"
    if game.paused:
        status += "  [PAUSED]"
    if not game.alive:
        status = f"GAME OVER  score {game.score}  (R restart)"
    screen.blit(font.render(status, True, TEXT), (10, y0 + 8))

    line2 = f"gesture:{gesture:<10} cmd:{command:<6} FPS:{fps:4.1f}"
    screen.blit(small.render(line2, True, DIM), (10, y0 + 38))
    screen.blit(small.render("C recalibrate  Q quit", True, DIM),
                (game.width - 200, y0 + 38))


def main():
    pygame.init()
    game = SnakeGame()
    screen = pygame.display.set_mode((game.width, game.height + 64))
    pygame.display.set_caption("Week 7 - Gesture Snake (HUD + calibration)")
    fonts = (pygame.font.SysFont("consolas", 20),
             pygame.font.SysFont("consolas", 14))
    clock = pygame.time.Clock()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open webcam.")
        pygame.quit()
        return
    tracker = HandTracker(draw=True)
    smoother = GestureSmoother(window=5, min_votes=3)
    calibrator = Calibrator(frames_required=20)

    prev_time = time.time()
    fps = 0.0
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
                elif event.key == pygame.K_c:
                    calibrator.reset()
                    smoother.reset()

        # --- Vision step ---------------------------------------------------
        ok, frame = cap.read()
        raw_gesture = "NO_HAND"
        lm_list = None
        if ok:
            frame = cv2.flip(frame, 1)
            lm_list, hand_label = tracker.process(frame)
            if lm_list:
                raw_gesture = classify(lm_list, hand_label)

        stable = smoother.update(raw_gesture)

        # --- Calibration gate ---------------------------------------------
        if not calibrator.done:
            scale = hand_scale(lm_list) if lm_list else None
            calibrator.update(raw_gesture, scale)
        else:
            command = gesture_to_command(stable, lm_list) if lm_list else NONE
            # Directions every frame; pause/resume only on a fresh change.
            if command in (PAUSE, RESUME):
                if smoother.just_changed:
                    game.handle_command(command)
            else:
                game.handle_command(command)

            if accumulated >= game.speed_ms():
                accumulated = 0
                game.tick()

        # --- FPS -----------------------------------------------------------
        now = time.time()
        if now > prev_time:
            fps = 0.9 * fps + 0.1 * (1.0 / (now - prev_time))
        prev_time = now

        # --- Camera window -------------------------------------------------
        if ok:
            h, w = frame.shape[:2]
            cv2.rectangle(frame, (0, 0), (w, 40), (0, 0, 0), -1)
            label = ("CALIBRATING" if not calibrator.done
                     else f"{stable}")
            cv2.putText(frame, label, (10, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow("Camera (press q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                running = False

        # --- Game window ---------------------------------------------------
        cmd_shown = gesture_to_command(stable, lm_list) if lm_list else NONE
        screen.fill(BG)
        game.draw(screen)
        draw_hud(screen, fonts, game, stable, cmd_shown, fps,
                 not calibrator.done, calibrator.fraction)
        pygame.display.flip()

    cap.release()
    tracker.close()
    cv2.destroyAllWindows()
    pygame.quit()


if __name__ == "__main__":
    main()
