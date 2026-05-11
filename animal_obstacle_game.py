"""
Animal maze game: multiple levels, collectible carrots, score, and run timer.
Move with arrows / WASD or the on-screen D-pad. TAB switches animal.
Timer tracks the full run until the final goal; press R to reset.
"""

from __future__ import annotations

import pygame
import sys
from typing import List, Tuple

# --- Constants ---
CELL = 48
COLS, ROWS = 14, 10
WIDTH = COLS * CELL
HUD_H = 82
HEIGHT = ROWS * CELL + HUD_H

FPS = 60
PLAYER_SPEED = 4

TILE_EMPTY = 0
TILE_WALL = 1
TILE_GOAL = 2
TILE_CARROT = 3

CARROT_POINTS = 25
GOAL_BONUS = 100

# Colors
SKY = (135, 206, 235)
GRASS_LIGHT = (144, 238, 144)
GRASS_DARK = (107, 183, 107)
OBSTACLE = (101, 67, 33)
OBSTACLE_EDGE = (139, 90, 43)
GOAL = (255, 215, 0)
GOAL_GLOW = (255, 248, 180)
HUD_BG = (45, 52, 54)
PAD_BG = (52, 73, 94)
PAD_FG = (236, 240, 241)
PAD_ACTIVE = (46, 204, 113)
CARROT_ORANGE = (241, 148, 49)
CARROT_DEEP = (211, 84, 0)
CARROT_TOP = (39, 174, 96)


# Grid: 0 empty, 1 wall, 2 goal, 3 carrot. Spawn = (row, col).
LevelSpec = Tuple[List[List[int]], Tuple[int, int]]

LEVELS: list[LevelSpec] = [
    (
        [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1, 0, 0, 3, 0, 0, 1, 3, 0, 1],
            [1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1],
            [1, 0, 1, 0, 0, 3, 0, 0, 1, 0, 0, 0, 0, 1],
            [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
            [1, 0, 0, 0, 0, 0, 1, 0, 0, 3, 0, 1, 0, 1],
            [1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1],
            [1, 3, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
            [1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 2, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        ],
        (1, 1),
    ),
    (
        [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 3, 0, 0, 0, 1, 3, 0, 0, 0, 0, 3, 1],
            [1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1],
            [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1],
            [1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1],
            [1, 3, 0, 0, 0, 0, 0, 3, 1, 0, 0, 0, 0, 1],
            [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
            [1, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 1, 0, 1],
            [1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 2, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        ],
        (1, 1),
    ),
    (
        [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 1, 3, 0, 0, 0, 0, 3, 1, 3, 0, 0, 1],
            [1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1],
            [1, 0, 0, 0, 0, 3, 1, 0, 0, 0, 0, 1, 0, 1],
            [1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1],
            [1, 3, 0, 0, 0, 0, 0, 0, 1, 3, 0, 1, 0, 1],
            [1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1],
            [1, 0, 0, 3, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
            [1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 2, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        ],
        (1, 1),
    ),
    (
        [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 3, 0, 1, 0, 3, 0, 1, 3, 0, 1, 3, 0, 1],
            [1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1],
            [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1],
            [1, 0, 0, 0, 3, 0, 0, 3, 0, 0, 3, 0, 0, 1],
            [1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
            [1, 3, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 3, 1],
            [1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1],
            [1, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 2, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        ],
        (2, 1),
    ),
]


def draw_animal(surface: pygame.Surface, rect: pygame.Rect, kind: str) -> None:
    cx, cy = rect.centerx, rect.centery
    body_w, body_h = int(rect.width * 0.55), int(rect.height * 0.45)
    body = pygame.Rect(0, 0, body_w, body_h)
    body.center = (cx, cy + 3)

    if kind == "fox":
        fur = (230, 126, 34)
        belly = (241, 196, 113)
        nose = (192, 57, 43)
    elif kind == "rabbit":
        fur = (189, 195, 199)
        belly = (236, 240, 241)
        nose = (231, 76, 60)
    else:
        fur = (121, 85, 72)
        belly = (165, 132, 118)
        nose = (44, 62, 80)

    ear_off = body_w // 3
    pygame.draw.circle(surface, fur, (cx - ear_off, cy - body_h // 2), body_h // 4)
    pygame.draw.circle(surface, fur, (cx + ear_off, cy - body_h // 2), body_h // 4)

    pygame.draw.ellipse(surface, fur, body)
    belly_rect = body.inflate(-body_w // 4, -body_h // 4)
    belly_rect.move_ip(0, body_h // 8)
    pygame.draw.ellipse(surface, belly, belly_rect)

    pygame.draw.circle(surface, fur, (cx, cy - 2), body_h // 3)
    pygame.draw.circle(surface, (30, 30, 30), (cx - 5, cy - 5), 3)
    pygame.draw.circle(surface, (30, 30, 30), (cx + 5, cy - 5), 3)
    pygame.draw.circle(surface, nose, (cx, cy + 2), 3)


def draw_carrot(surface: pygame.Surface, rect: pygame.Rect) -> None:
    cx, cy = rect.centerx, rect.centery + 2
    body = pygame.Rect(cx - 7, cy - 8, 14, 18)
    pygame.draw.ellipse(surface, CARROT_ORANGE, body)
    pygame.draw.ellipse(surface, CARROT_DEEP, body.inflate(-4, -6))
    pygame.draw.polygon(surface, CARROT_TOP, [(cx - 3, cy - 14), (cx + 3, cy - 14), (cx, cy - 8)])


def build_dpad(center_x: int, center_y: int, size: int = 26, gap: int = 4) -> dict[str, pygame.Rect]:
    half = size // 2
    return {
        "up": pygame.Rect(center_x - half, center_y - size - gap - half, size, size),
        "down": pygame.Rect(center_x - half, center_y + gap + half, size, size),
        "left": pygame.Rect(center_x - size - gap - half, center_y - half, size, size),
        "right": pygame.Rect(center_x + gap + half, center_y - half, size, size),
    }


def draw_dpad(surface: pygame.Surface, pads: dict[str, pygame.Rect], active: set[str]) -> None:
    for name, r in pads.items():
        col = PAD_ACTIVE if name in active else PAD_BG
        pygame.draw.rect(surface, col, r, border_radius=4)
        pygame.draw.rect(surface, PAD_FG, r, 1, border_radius=4)
    tri = 7

    def arrow_up(rx: pygame.Rect) -> None:
        cx, cy = rx.centerx, rx.centery + 2
        pygame.draw.polygon(surface, PAD_FG, [(cx, cy - tri), (cx - tri, cy + tri // 2), (cx + tri, cy + tri // 2)])

    def arrow_down(rx: pygame.Rect) -> None:
        cx, cy = rx.centerx, rx.centery - 2
        pygame.draw.polygon(surface, PAD_FG, [(cx, cy + tri), (cx - tri, cy - tri // 2), (cx + tri, cy - tri // 2)])

    def arrow_left(rx: pygame.Rect) -> None:
        cx, cy = rx.centerx + 2, rx.centery
        pygame.draw.polygon(surface, PAD_FG, [(cx - tri, cy), (cx + tri // 2, cy - tri), (cx + tri // 2, cy + tri)])

    def arrow_right(rx: pygame.Rect) -> None:
        cx, cy = rx.centerx - 2, rx.centery
        pygame.draw.polygon(surface, PAD_FG, [(cx + tri, cy), (cx - tri // 2, cy - tri), (cx - tri // 2, cy + tri)])

    arrow_up(pads["up"])
    arrow_down(pads["down"])
    arrow_left(pads["left"])
    arrow_right(pads["right"])


def obstacle_rects(grid: list[list[int]]) -> list[pygame.Rect]:
    out: list[pygame.Rect] = []
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v == TILE_WALL:
                out.append(pygame.Rect(c * CELL, r * CELL, CELL, CELL))
    return out


def goal_cell(grid: list[list[int]]) -> Tuple[int, int]:
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v == TILE_GOAL:
                return (c, r)
    raise ValueError("Level grid must contain exactly one goal tile (2)")


def carrot_rects(grid: list[list[int]]) -> list[pygame.Rect]:
    rects: list[pygame.Rect] = []
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v == TILE_CARROT:
                rects.append(pygame.Rect(c * CELL + 12, r * CELL + 12, CELL - 24, CELL - 24))
    return rects


def spawn_player_rect(spawn_rc: Tuple[int, int]) -> pygame.Rect:
    sr, sc = spawn_rc
    return pygame.Rect(sc * CELL + 6, sr * CELL + 6, CELL - 12, CELL - 12)


def format_elapsed(ms: int) -> str:
    """Format milliseconds as M:SS.hh (centiseconds)."""
    if ms < 0:
        ms = 0
    centis = (ms % 1000) // 10
    total_sec = ms // 1000
    m, s = divmod(total_sec, 60)
    return f"{m}:{s:02d}.{centis:02d}"


def load_level_state(level_index: int) -> Tuple[list[pygame.Rect], pygame.Rect, list[pygame.Rect], pygame.Rect]:
    grid, spawn = LEVELS[level_index]
    obstacles = obstacle_rects(grid)
    gc, gr = goal_cell(grid)
    goal_rect = pygame.Rect(gc * CELL + 8, gr * CELL + 8, CELL - 16, CELL - 16)
    carrots = carrot_rects(grid)
    player = spawn_player_rect(spawn)
    return obstacles, goal_rect, carrots, player


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Animal Obstacle Run — Levels & carrots")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Menlo", 18)
    font_small = pygame.font.SysFont("Menlo", 14)

    bounds = pygame.Rect(0, 0, COLS * CELL, ROWS * CELL)

    level_idx = 0
    score = 0
    game_complete = False
    prev_on_goal = False

    obstacles: list[pygame.Rect]
    goal_rect: pygame.Rect
    carrots: list[pygame.Rect]
    player: pygame.Rect

    obstacles, goal_rect, carrots, player = load_level_state(level_idx)

    run_start_ticks = pygame.time.get_ticks()
    final_time_ms: int | None = None

    animals = ["fox", "rabbit", "bear"]
    animal_idx = 0

    def collide_obstacles(rect: pygame.Rect) -> bool:
        return any(rect.colliderect(o) for o in obstacles)

    def try_move(dx: int, dy: int) -> None:
        if dx:
            test = player.copy()
            test.x += dx
            test.clamp_ip(bounds)
            if not collide_obstacles(test):
                player.x = test.x
        if dy:
            test = player.copy()
            test.y += dy
            test.clamp_ip(bounds)
            if not collide_obstacles(test):
                player.y = test.y

    def restart_game() -> None:
        nonlocal level_idx, score, game_complete, prev_on_goal, obstacles, goal_rect, carrots, player
        nonlocal run_start_ticks, final_time_ms
        level_idx = 0
        score = 0
        game_complete = False
        prev_on_goal = False
        obstacles, goal_rect, carrots, player = load_level_state(level_idx)
        run_start_ticks = pygame.time.get_ticks()
        final_time_ms = None

    pad_center = (WIDTH - 76, ROWS * CELL + HUD_H // 2 + 2)
    dpad = build_dpad(pad_center[0], pad_center[1])

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                if event.key == pygame.K_TAB:
                    animal_idx = (animal_idx + 1) % len(animals)
                if event.key == pygame.K_r:
                    restart_game()

        dx = dy = 0
        if not game_complete:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= PLAYER_SPEED
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += PLAYER_SPEED
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= PLAYER_SPEED
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += PLAYER_SPEED

            pad_active_check: set[str] = set()
            if pygame.mouse.get_pressed()[0]:
                mx, my = pygame.mouse.get_pos()
                for name, r in dpad.items():
                    if r.collidepoint(mx, my):
                        pad_active_check.add(name)
                        if name == "left":
                            dx -= PLAYER_SPEED
                        elif name == "right":
                            dx += PLAYER_SPEED
                        elif name == "up":
                            dy -= PLAYER_SPEED
                        elif name == "down":
                            dy += PLAYER_SPEED
        else:
            pad_active_check = set()

        if dx or dy:
            try_move(dx, dy)

        i = 0
        while i < len(carrots):
            if player.colliderect(carrots[i]):
                score += CARROT_POINTS
                carrots.pop(i)
            else:
                i += 1

        on_goal = player.colliderect(goal_rect)
        if on_goal and not prev_on_goal and not game_complete:
            score += GOAL_BONUS
            if level_idx + 1 >= len(LEVELS):
                game_complete = True
            else:
                level_idx += 1
                obstacles, goal_rect, carrots, player = load_level_state(level_idx)
        prev_on_goal = on_goal

        if game_complete:
            if final_time_ms is None:
                final_time_ms = pygame.time.get_ticks() - run_start_ticks
            elapsed_ms = final_time_ms
        else:
            elapsed_ms = pygame.time.get_ticks() - run_start_ticks

        pad_active = pad_active_check if not game_complete else set()

        screen.fill(SKY)
        play = pygame.Surface((COLS * CELL, ROWS * CELL))
        for r in range(ROWS):
            for c in range(COLS):
                color = GRASS_LIGHT if (r + c) % 2 == 0 else GRASS_DARK
                pygame.draw.rect(play, color, (c * CELL, r * CELL, CELL, CELL))

        for o in obstacles:
            pygame.draw.rect(play, OBSTACLE, o)
            pygame.draw.rect(play, OBSTACLE_EDGE, o, 2)

        pygame.draw.rect(play, GOAL_GLOW, goal_rect.inflate(6, 6), border_radius=8)
        pygame.draw.rect(play, GOAL, goal_rect, border_radius=8)

        for cr in carrots:
            draw_carrot(play, cr)

        draw_animal(play, player, animals[animal_idx])
        screen.blit(play, (0, 0))

        hud_top = ROWS * CELL
        pygame.draw.rect(screen, HUD_BG, pygame.Rect(0, hud_top, WIDTH, HUD_H))

        level_disp = level_idx + 1 if not game_complete else len(LEVELS)
        stats = (
            f"Level {level_disp}/{len(LEVELS)}   Score {score}   "
            f"Time {format_elapsed(elapsed_ms)}   Carrots left {len(carrots)}"
        )
        screen.blit(font.render(stats, True, (238, 238, 238)), (12, hud_top + 6))

        if game_complete:
            status = (
                f"All levels clear! Score {score}  Time {format_elapsed(elapsed_ms)}  "
                "Press R to play again."
            )
        elif on_goal:
            status = "Goal!"
        else:
            status = "Grab carrots (+25), beat the clock, reach the gold goal (+100)."
        screen.blit(font_small.render(status, True, (178, 190, 195)), (12, hud_top + 30))

        hint = "Arrows / WASD / D-pad — move   TAB — animal   R — restart   ESC — quit"
        screen.blit(font_small.render(hint, True, (129, 140, 145)), (12, hud_top + 52))
        draw_dpad(screen, dpad, pad_active)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
