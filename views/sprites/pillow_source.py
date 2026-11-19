"""
views/sprites/pillow_source.py — PillowSpriteSource: ретро-арт через Pillow.

Использует ASCII-карты из procedural (герой/враги), раскрашивает их по
ретро-палитре (постеризация) через Pillow и конвертирует в pygame.Surface.
Реализует SpriteSource (OCP) -> регистрируется в SpriteCache без изменения
рендера.

Порядок: Grid -> Pillow-RGB -> палитризация -> масштаб (NEAREST) ->
pygame.image.load (через BytesIO, безопасно без дисплея).
"""

from __future__ import annotations

import io

import pygame

from views.sprites import procedural as _proc
from views.sprites.pillow_palette import apply_retro_palette


class PillowSpriteSource:
    """Генерирует ретро-спрайты из ASCII-карт + ретро-палитры (Pillow)."""

    _SUPPORTED = (
        "player_idle",
        "player_run/left",
        "player_run/right",
        "player_jump",
        "enemy_walk",
    )

    def __init__(self, config, scale: int = 4):
        self._cfg = config
        self._scale = scale
        base_w = len(_proc._HERO_IDLE[0])
        base_h = len(_proc._HERO_IDLE)
        self._size = (base_w * scale, base_h * scale)

    def size(self) -> tuple[int, int]:
        return self._size

    def supports(self, key: str) -> bool:
        return key in self._SUPPORTED

    def frames(self, key: str, frame_count: int) -> list[pygame.Surface]:
        if not self.supports(key):
            raise KeyError(f"PillowSpriteSource не поддерживает '{key}'")
        if key.startswith("player"):
            poses = [_proc._HERO_IDLE, _proc._HERO_RUN_1, _proc._HERO_RUN_2]
        elif key == "enemy_walk":
            poses = [_proc._WALKER_IDLE]
        else:
            return []
        return [self._grid_to_surface(p) for p in poses]

    # --- grid -> Pillow(palette) -> pygame.Surface ---
    def _grid_to_surface(self, grid) -> pygame.Surface:
        try:
            from PIL import Image
        except Exception:
            # Pillow недоступен — обычный pygame-поверх без палитры.
            return _proc.render_grid(grid, self._scale)

        w = len(grid[0])
        h = len(grid)
        img = Image.new("RGB", (w, h))
        px = img.load()
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                px[x, y] = _proc._resolve_color(ch, {})

        # Ретро-палитра (постеризация)
        img = apply_retro_palette(img)

        # Масштаб до итогового размера (NEAREST сохраняет пиксельность)
        img = img.resize((w * self._scale, h * self._scale), Image.NEAREST)

        # Pillow -> pygame через BytesIO (надёжно, без дисплея)
        buf = io.BytesIO()
        img_rgb = img.convert("RGB")
        img_rgb.save(buf, format="PNG")
        buf.seek(0)
        return pygame.image.load(buf)
