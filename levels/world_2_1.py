# -*- coding: utf-8 -*-
"""World 2-1 — модуль уровня для платформера «Jump & Reach the Flag».

Стиль кода согласован с архитектурой из AUDIT.md:
  - Data-driven построение уровня из `world_2_1_data.LEVEL_DATA` (как `LevelBuilder`);
  - MVC: модель (Level) НЕ знает о pygame-отрисовке; View-классы читают DTO через
    `get_tiles_dto()`;
  - коллизии вынесены в отдельный `CollisionSystem` (по мотивам `CollisionDirector`);
  - реестр спрайтов персонажа через простой `ViewFactory`-подобный словарь
    `SPRITE_REGISTRY`, чтобы подключать нарезанные спрайты Марио одним местом.

Модуль автономен (не зависит от остального проекта): его можно вставить в
`levels/` и дополнительно переиспользовать `CollisionSystem`, физику и Player из
проекта пользователя.
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional

# ---------------------------------------------------------------- импорт данных
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

try:
    from world_2_1_data import LEVEL_DATA, TILE, LEVEL_COLS, GROUND_Y
except ImportError:  # pragma: no cover - фолбэк для запуска вручную
    from .world_2_1_data import LEVEL_DATA, TILE, LEVEL_COLS, GROUND_Y


# ==============================================================   СПРАЙТЫ МАРИО
# Реестр кадров нарезанных спрайтов. Пользователь подменяет пути/словари на свои.
# Каждый ключ -> (width, height, список путей к кадрам или surface).
SPRITE_REGISTRY: Dict[str, dict] = {
    # Пример-плейсхолдеры. Подключите реальные кадры персонажа:
    "run":         {"size": (16, 16), "frames": [None, None, None]},
    "idle":        {"size": (16, 16), "frames": [None]},
    "jump":        {"size": (16, 16), "frames": [None]},
    "fall":        {"size": (16, 16), "frames": [None]},
    # Тайлы уровня (если хотите рисовать картинками, а не цветами):
    "ground":      {"size": (16, 16), "surface": None},
    "brick":       {"size": (16, 16), "surface": None},
    "q_block":     {"size": (16, 16), "surface": None},
    "pipe_top_l":  {"size": (16, 16), "surface": None},
    "pipe_top_r":  {"size": (16, 16), "surface": None},
    "pipe_body_l": {"size": (16, 16), "surface": None},
    "pipe_body_r": {"size": (16, 16), "surface": None},
    "coin":        {"size": (16, 16), "surface": None},
    "goomba":      {"size": (16, 16), "frames": [None, None]},
}


class SpriteLoader:
    """Загружает нарезанные спрайты в реестр (вместо None-плейсхолдеров).

    Кладите плитки/кадры в папку и передавайте пути как {key: [path, ...]}.
    """

    def __init__(self, registry: Dict[str, dict] = SPRITE_REGISTRY) -> None:
        self.registry = registry

    def load(self, paths: Dict[str, List[str]]) -> None:
        for key, fp_list in paths.items():
            if key not in self.registry:
                continue
            entry = self.registry[key]
            surf_frames: List[Optional[pygame.Surface]] = []
            for fp in fp_list:
                if fp and os.path.exists(fp):
                    srf = pygame.image.load(fp).convert_alpha()
                    surf_frames.append(srf)
                else:
                    surf_frames.append(None)
            if "frames" in entry and surf_frames:
                entry["frames"] = surf_frames
            elif surf_frames and surf_frames[0] is not None:
                entry["surface"] = surf_frames[0]


# ==============================================================   МОДЕЛЬ ДТО
class TileDTO:
    """Неизменяемое описание тайла для View. (Аналог ModelVisualData в AUDIT.)"""

    __slots__ = ("tile_type", "x", "y", "px", "py", "solid")

    def __init__(self, tile_type: str, x: int, y: int, solid: bool) -> None:
        self.tile_type = tile_type
        self.x = x
        self.y = y
        self.px = x * TILE
        self.py = y * TILE
        self.solid = solid


# ==============================================================   КОЛЛИЗИИ
class CollisionSystem:
    """Проверка столкновений прямоугольников с миром тайлов.

    Работает с pygame.Rect (модель). В проекте пользователя уже есть
    CollisionDirector/geometry — здесь дубликат, чтобы модуль был автономным.
    """

    def __init__(self, tiles: List[TileDTO]) -> None:
        self._tiles = tiles
        self._solid = [t for t in tiles if t.solid]

    def get_solid_rects(self) -> List[pygame.Rect]:
        return [pygame.Rect(t.px, t.py, TILE, TILE) for t in self._solid]

    def collide_rect(self, rect: pygame.Rect) -> List[pygame.Rect]:
        """Возвращает список твёрдых тайлов, пересекающих rect."""
        result = []
        for s in self._solid:
            r = pygame.Rect(s.px, s.py, TILE, TILE)
            if r.colliderect(rect):
                result.append(r)
        return result

    def is_on_ground(self, rect: pygame.Rect) -> bool:
        """True, если под подошвой rect есть твёрдый тайл вплотную снизу."""
        probe = rect.move(0, 2)
        return bool(self.collide_rect(probe))

    def resolve(self, rect: pygame.Rect, vel_x: float, vel_y: float) -> List[str]:
        """Простейшее разрешение коллизий. Возвращает список направлений,
        по которым движение было заморожено: "left","right","up","down"."""
        hits = self.collide_rect(rect)
        blocked = []
        if vel_x > 0:
            for r in hits:
                if r.left <= rect.right and r.right > rect.right:
                    rect.right = r.left
                    blocked.append("right")
        elif vel_x < 0:
            for r in hits:
                if r.right >= rect.left and r.left < rect.left:
                    rect.left = r.right
                    blocked.append("left")
        if vel_y > 0:
            for r in self.collide_rect(rect):
                if r.top <= rect.bottom and r.bottom > rect.bottom:
                    rect.bottom = r.top
                    blocked.append("down")
        elif vel_y < 0:
            for r in self.collide_rect(rect):
                if r.bottom >= rect.top and r.top < rect.top:
                    rect.top = r.bottom
                    blocked.append("up")
        return blocked


# ==============================================================   СУЩНОСТИ ВРАГОВ
class Enemy:
    """Враг-Гумба. Ходит сам, игрок может на него прыгнуть."""

    def __init__(self, etype: str, x: int, y: int, speed: float = -1.2) -> None:
        self.type = etype
        self.rect = pygame.Rect(int(x * TILE), int(y * TILE), TILE, TILE)
        self.speed = speed
        self.alive = True
        self.squashed = False
        self._anim_t = 0.0

    def update(self, dt: float, collisions: CollisionSystem, camera_x: int) -> None:
        if not self.alive:
            return
        self._anim_t += dt
        self.rect.x += int(self.speed * dt * 60)
        # не уходить с экрана/налево бесконечно
        floor = collisions.collide_rect(self.rect.move(0, 2))
        if not floor:
            # перекрытие края платформы/пола — развернёмся
            self.speed = -self.speed
        # гравитация лёгкая (заземлены)
        hits = collisions.collide_rect(self.rect.move(0, 1))
        if not hits:
            self.rect.y += 1

    def get_visual_data(self) -> dict:
        return {"type": self.type, "rect": self.rect, "frame": int(self._anim_t * 4) % 2,
                "squashed": self.squashed}


# ==============================================================   МОНЕТЫ
class Coin:
    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
        self.collected = False

    def get_visual_data(self) -> dict:
        return {"rect": self.rect, "collected": self.collected}


# ==============================================================   УРОВЕНЬ (модель)
class Level:
    """Модель уровня World 2-1. Строится из LEVEL_DATA (data-driven).

    Не знает про окно/отрисовку — только тайлы, DTO, коллизии.
    """

    def __init__(self, data: dict = LEVEL_DATA, sprite_paths: Optional[Dict[str, List[str]]] = None) -> None:
        self.data = data
        self.tile = TILE
        self.cols = LEVEL_COLS
        self.ground_y = GROUND_Y

        # --- построение тайлов ---
        self.tiles_dto: List[TileDTO] = self._build_tiles(data)
        self.collisions = CollisionSystem(self.tiles_dto)
        self.solid_fingerprint = len(self.tiles_dto)

        # --- объекты ---
        self.pipes = [pygame.Rect(p["x"] * TILE, p["y"] * TILE, 2 * TILE, (GROUND_Y - p["y"]) * TILE)
                      for p in data["pipes"]]
        # добавим трубы в коллизии (заполним их полыми, но стены твёрдые)
        # (для простоты трубы считаем прямоугольником) -- добавим в solid-bricks
        self.coins = [Coin(c["x"], c["y"]) for c in data["coins"]]
        self.enemies = [Enemy(e["type"], e["x"], GROUND_Y - 1) for e in data["enemies"]]
        self.hills = data.get("hills", [])
        self.underground = data.get("underground")
        self.player_spawn = data["player_spawn"]
        self.goal = data["goal"]
        self.goal_rect = pygame.Rect(self.goal["x"] * TILE, self.goal["y"] * TILE, TILE, 2 * TILE)

        # --- загрузка спрайтов ---
        self.sprites = SPRITE_REGISTRY
        if sprite_paths:
            SpriteLoader(self.sprites).load(sprite_paths)

    # ---- построение ----
    def _build_tiles(self, data: dict) -> List[TileDTO]:
        solid_types = {"ground", "brick", "?"}
        out: List[TileDTO] = []
        for t in data["tiles"]:
            out.append(TileDTO(t["tile"], t["x"], t["y"], t["tile"] in solid_types))
        return out

    def get_tiles_dto(self) -> List[TileDTO]:
        """DTO для View — без pygame-зависимости в модели (как в AUDIT)."""
        return self.tiles_dto

    def world_width_px(self) -> int:
        return self.cols * TILE

    def world_height_px(self) -> int:
        return (self.ground_y + 11) * TILE

    # ---- геймплей ----
    def collect_coin(self, rect: pygame.Rect) -> int:
        """Собирает монеты, задетые rect. Возвращает число собранных."""
        n = 0
        for c in self.coins:
            if not c.collected and c.rect.colliderect(rect):
                c.collected = True
                n += 1
        return n

    def update(self, dt: float, camera_x: int) -> None:
        for e in self.enemies:
            e.update(dt, self.collisions, camera_x)

    def get_visible(self, camera_x: int, view_w: int):
        """Вернёт (tiles_dto, pipes, coins, enemies, goal_rect) видимое в камере."""
        x0 = camera_x - TILE
        x1 = camera_x + view_w + TILE
        vis_tiles = [t for t in self.tiles_dto if x0 <= t.px <= x1]
        vis_coins = [c for c in self.coins if not c.collected and x0 <= c.rect.x <= x1]
        vis_enemies = [e for e in self.enemies if e.alive and x0 <= e.rect.x <= x1]
        return vis_tiles, self.pipes, vis_coins, vis_enemies, self.goal_rect


# ==============================================================   ПРИМЕР-МОСТ
# Пример, как встроить игрока из проекта пользователя в этот уровень.
# Здесь приведена минимальная заготовка Player, чтобы модуль был запускаем автономно.
class DemoPlayer:
    """Мини-игрок для автономного демо (замените Player'ом из проекта)."""

    def __init__(self, spawn: dict):
        self.rect = pygame.Rect(spawn["x"] * TILE, spawn["y"] * TILE, TILE, TILE - 1)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.facing = 1

    def update(self, dt: float, keys, collisions: CollisionSystem) -> None:
        acc = 0.5
        self.vx *= 0.85
        if keys.get(pygame.K_LEFT):
            self.vx -= acc
            self.facing = -1
        if keys.get(pygame.K_RIGHT):
            self.vx += acc
            self.facing = 1
        self.vx = max(-6, min(6, self.vx))
        # гравитация
        self.vy = min(14.0, self.vy + 0.6)
        if keys.get(pygame.K_SPACE) and self.on_ground:
            self.vy = -9.5
            self.on_ground = False
        # движение X
        self.rect.x += int(self.vx)
        collisions.resolve(self.rect, self.vx, 0)
        # движение Y
        hits = collisions.collide_rect(self.rect.move(0, 1))
        on_ground_before = bool(hits)
        self.rect.y += int(self.vy)
        blocked = collisions.resolve(self.rect, 0, self.vy)
        if "down" in blocked:
            self.vy = 0
            self.on_ground = True


# ==============================================================   ЗАПУСК-ДЕМО
if __name__ == "__main__":       # python world_2_1.py  -> автономная демо-петля
    pygame.init()
    WIN_W, WIN_H = 640, GROUND_Y * TILE + TILE
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    clock = pygame.time.Clock()

    level = Level()
    player = DemoPlayer(level.player_spawn)
    camera_x = 0
    run = True
    fps_font = pygame.font.SysFont("monospace", 14)
    while run:
        dt = clock.tick(60) / 1000.0
        keys = pygame.key.get_pressed()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                run = False
        player.update(dt, keys, level.collisions)
        level.update(dt, camera_x)
        level.collect_coin(player.rect)
        camera_x = max(0, min(player.rect.x - 200, level.world_width_px() - WIN_W))

        screen.fill((92, 148, 252))  # фон-небо
        tiles, pipes, coins, enemies, goal = level.get_visible(camera_x, WIN_W)
        for t in tiles:
            c = {"ground": (200, 76, 12), "brick": (200, 76, 12), "?": (252, 184, 60)}.get(t.tile_type)
            pygame.draw.rect(screen, c, (t.px - camera_x, t.py, TILE, TILE))
            if t.tile_type == "?":
                pygame.draw.rect(screen, (0, 0, 0), (t.px - camera_x + 2, t.py + 2, TILE - 4, TILE - 4), 1)
        for p in pipes:
            pygame.draw.rect(screen, (0, 168, 0), (p.x - camera_x, p.y, p.width, p.height))
        for c in coins:
            pygame.draw.ellipse(screen, (255, 220, 60), (c.rect.x - camera_x, c.rect.y, TILE - 2, TILE - 2))
        for e in enemies:
            color = (150, 60, 20) if not e.squashed else (90, 40, 15)
            pygame.draw.ellipse(screen, color, (e.rect.x - camera_x, e.rect.y, TILE, TILE))
        pygame.draw.rect(screen, (255, 255, 255),
                         (player.rect.x - camera_x, player.rect.y, player.rect.width, player.rect.height))
        pygame.draw.rect(screen, (0, 200, 0), (goal.x - camera_x, goal.y, goal.w, goal.h))
        screen.blit(fps_font.render("World 2-1 demo  (arrows=move, space=jump)", True, (255, 255, 255)), (8, 8))
        pygame.display.flip()
    pygame.quit()
