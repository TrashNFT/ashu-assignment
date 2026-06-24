"""Week 8 — Gesture Controlled Arcade Game (final).

The polished, single-window game. The webcam preview is embedded inside the
Pygame window alongside the board, with a menu, calibration, live HUD and a
game-over screen. Keyboard control works alongside gestures.

    python Week8_Final/main.py

Gestures: point to steer, FIST=pause, OPEN_PALM=resume/start.
Keys: Space start, arrows/WASD steer, P pause, R restart, C recalibrate, Q quit.
"""

import os
import sys
import time

import cv2
import pygame

_HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(_HERE, "..", "Week4_GestureModule"))
sys.path.insert(0, os.path.join(_HERE, "..", "Week5_Game"))
sys.path.insert(0, os.path.join(_HERE, "..", "Week7_HUD_Calibration"))

from gestures import HandTracker, classify, pointing_direction, hand_scale  # noqa: E402
from snake_engine import (  # noqa: E402
    SnakeGame, UP, DOWN, LEFT, RIGHT, PAUSE, RESUME, NONE, BG, TEXT, DIM,
)
from smoothing import GestureSmoother, Calibrator  # noqa: E402

# --- Layout ---------------------------------------------------------------
CELL = 24
COLS, ROWS = 20, 18
BOARD_W, BOARD_H = COLS * CELL, ROWS * CELL          # 480 x 432
CAM_W, CAM_H = 320, 240
HUD_H = 70
PAD = 12
WIN_W = BOARD_W + CAM_W + 3 * PAD                    # board | camera
WIN_H = max(BOARD_H, CAM_H + 120) + HUD_H

# Game states.
MENU, CALIBRATE, PLAY, GAMEOVER = "MENU", "CALIBRATE", "PLAY", "GAMEOVER"

_DIR_TO_CMD = {"UP": UP, "DOWN": DOWN, "LEFT": LEFT, "RIGHT": RIGHT}
KEY_DIR = {
    pygame.K_UP: UP, pygame.K_w: UP, pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT, pygame.K_a: LEFT, pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
}


def cv_to_surface(frame_bgr, size):
    """Convert a BGR OpenCV frame to a Pygame surface scaled to `size`."""
    frame = cv2.resize(frame_bgr, size)
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    # Pygame surfaces are column-major; rotating + flipping matches orientation.
    return pygame.image.frombuffer(frame.tobytes(), size, "RGB")


def gesture_to_command(gesture, lm_list):
    if gesture == "POINT" and lm_list:
        return _DIR_TO_CMD.get(pointing_direction(lm_list), NONE)
    if gesture == "FIST":
        return PAUSE
    if gesture == "OPEN_PALM":
        return RESUME
    return NONE


class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        pygame.display.set_caption("Gesture Controlled Arcade Game")
        self.big = pygame.font.SysFont("consolas", 30, bold=True)
        self.font = pygame.font.SysFont("consolas", 20)
        self.small = pygame.font.SysFont("consolas", 14)
        self.clock = pygame.time.Clock()

        self.game = SnakeGame(cols=COLS, rows=ROWS, cell=CELL)
        self.smoother = GestureSmoother(window=5, min_votes=3)
        self.calibrator = Calibrator(frames_required=20)
        self.state = MENU
        self.high_score = 0

        self.cap = cv2.VideoCapture(0)
        self.has_cam = self.cap.isOpened()
        self.tracker = HandTracker(draw=True) if self.has_cam else None

        self.prev_time = time.time()
        self.fps = 0.0
        self.accum = 0
        self.cam_surface = None
        self.raw_gesture = "NO_HAND"
        self.stable = "NO_HAND"

    # --- Vision --------------------------------------------------------
    def read_hand(self):
        """Grab a frame, classify, update smoother. Returns lm_list or None."""
        self.raw_gesture = "NO_HAND"
        lm_list = None
        if self.has_cam:
            ok, frame = self.cap.read()
            if ok:
                frame = cv2.flip(frame, 1)
                lm_list, hand_label = self.tracker.process(frame)
                if lm_list:
                    self.raw_gesture = classify(lm_list, hand_label)
                label = self.raw_gesture if self.state != CALIBRATE else "CALIBRATING"
                cv2.putText(frame, label, (8, 24), cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (0, 255, 0), 2)
                self.cam_surface = cv_to_surface(frame, (CAM_W, CAM_H))
        self.stable = self.smoother.update(self.raw_gesture)
        return lm_list

    # --- State handlers ------------------------------------------------
    def update(self, events, lm_list):
        if self.state == MENU:
            if self.stable == "OPEN_PALM" or self._pressed(events, pygame.K_SPACE):
                self.calibrator.reset()
                self.smoother.reset()
                self.state = CALIBRATE

        elif self.state == CALIBRATE:
            scale = hand_scale(lm_list) if lm_list else None
            self.calibrator.update(self.raw_gesture, scale)
            if self.calibrator.done or self._pressed(events, pygame.K_SPACE):
                self.game.reset()
                self.state = PLAY

        elif self.state == PLAY:
            # Keyboard steering (always available).
            for e in events:
                if e.type == pygame.KEYDOWN:
                    if e.key in KEY_DIR:
                        self.game.handle_command(KEY_DIR[e.key])
                    elif e.key == pygame.K_p:
                        self.game.handle_command(
                            RESUME if self.game.paused else PAUSE)
            # Gesture steering.
            cmd = gesture_to_command(self.stable, lm_list)
            if cmd in (PAUSE, RESUME):
                if self.smoother.just_changed:
                    self.game.handle_command(cmd)
            elif cmd != NONE:
                self.game.handle_command(cmd)

            if self.accum >= self.game.speed_ms():
                self.accum = 0
                self.game.tick()
            if not self.game.alive:
                self.high_score = max(self.high_score, self.game.score)
                self.state = GAMEOVER

        elif self.state == GAMEOVER:
            if self.stable == "OPEN_PALM" or self._pressed(events, pygame.K_r):
                self.game.reset()
                self.smoother.reset()
                self.state = PLAY

    @staticmethod
    def _pressed(events, key):
        return any(e.type == pygame.KEYDOWN and e.key == key for e in events)

    # --- Rendering -----------------------------------------------------
    def draw(self):
        self.screen.fill(BG)

        # Board on the left.
        board_origin = (PAD, PAD)
        self.game.draw(self.screen, origin=board_origin)
        pygame.draw.rect(self.screen, (60, 60, 75),
                         (PAD, PAD, BOARD_W, BOARD_H), width=2)

        # Camera panel on the right.
        cam_x = BOARD_W + 2 * PAD
        if self.cam_surface:
            self.screen.blit(self.cam_surface, (cam_x, PAD))
        else:
            pygame.draw.rect(self.screen, (30, 30, 40),
                             (cam_x, PAD, CAM_W, CAM_H))
            self.screen.blit(self.small.render("no camera", True, DIM),
                             (cam_x + 10, PAD + 10))
        pygame.draw.rect(self.screen, (60, 60, 75),
                         (cam_x, PAD, CAM_W, CAM_H), width=2)

        self._draw_side_panel(cam_x, PAD + CAM_H + 12)
        self._draw_hud()
        self._draw_state_overlay(board_origin)
        pygame.display.flip()

    def _draw_side_panel(self, x, y):
        lines = [
            f"State : {self.state}",
            f"Gesture: {self.stable}",
            f"FPS : {self.fps:4.1f}",
            f"Score: {self.game.score}   Best: {self.high_score}",
        ]
        for i, line in enumerate(lines):
            self.screen.blit(self.small.render(line, True, DIM), (x, y + i * 20))

    def _draw_hud(self):
        y = WIN_H - HUD_H + 6
        pygame.draw.rect(self.screen, (12, 12, 18), (0, WIN_H - HUD_H, WIN_W, HUD_H))
        self.screen.blit(self.font.render(
            "point=steer  fist=pause  palm=resume/start", True, TEXT), (PAD, y))
        self.screen.blit(self.small.render(
            "Space start  WASD/arrows steer  P pause  R restart  C recalibrate  Q quit",
            True, DIM), (PAD, y + 30))

    def _draw_state_overlay(self, board_origin):
        ox, oy = board_origin
        cx, cy = ox + BOARD_W // 2, oy + BOARD_H // 2

        def center(text, font, color, dy):
            surf = font.render(text, True, color)
            self.screen.blit(surf, (cx - surf.get_width() // 2, cy + dy))

        if self.state == MENU:
            self._dim_board(board_origin)
            center("GESTURE SNAKE", self.big, TEXT, -50)
            center("Show OPEN PALM or press Space", self.font, DIM, 0)
            center("to begin", self.font, DIM, 26)
        elif self.state == CALIBRATE:
            self._dim_board(board_origin)
            center("CALIBRATING", self.big, (250, 200, 90), -50)
            center("Hold an OPEN PALM in view", self.font, DIM, -8)
            bar_w = BOARD_W - 80
            bx, by = cx - bar_w // 2, cy + 30
            pygame.draw.rect(self.screen, (40, 40, 50), (bx, by, bar_w, 16),
                             border_radius=8)
            pygame.draw.rect(self.screen, (250, 200, 90),
                             (bx, by, int(bar_w * self.calibrator.fraction), 16),
                             border_radius=8)
        elif self.state == PLAY and self.game.paused:
            center("PAUSED", self.big, (250, 200, 90), -10)
            center("OPEN PALM to resume", self.small, DIM, 26)
        elif self.state == GAMEOVER:
            self._dim_board(board_origin)
            center("GAME OVER", self.big, (235, 90, 90), -40)
            center(f"Score {self.game.score}", self.font, TEXT, 4)
            center("OPEN PALM or press R to play again", self.small, DIM, 36)

    def _dim_board(self, board_origin):
        overlay = pygame.Surface((BOARD_W, BOARD_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, board_origin)

    # --- Main loop -----------------------------------------------------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60)
            self.accum += dt
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_ESCAPE, pygame.K_q):
                        running = False
                    elif e.key == pygame.K_c:
                        self.calibrator.reset()
                        self.smoother.reset()
                        self.state = CALIBRATE

            lm_list = self.read_hand()
            self.update(events, lm_list)

            now = time.time()
            if now > self.prev_time:
                self.fps = 0.9 * self.fps + 0.1 * (1.0 / (now - self.prev_time))
            self.prev_time = now

            self.draw()

        self.shutdown()

    def shutdown(self):
        if self.has_cam:
            self.cap.release()
            self.tracker.close()
        pygame.quit()


if __name__ == "__main__":
    App().run()
