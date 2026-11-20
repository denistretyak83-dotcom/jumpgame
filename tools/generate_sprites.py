"""
tools/generate_sprites.py — офлайн-генератор PNG-спрайтов (отладка арта).

Позволяет отрабатывать дизайн героев/врагов из ASCII-карт БЕЗ запуска игры:
- рендерит крупные превью (масштаб ×SCALE);
- переключает "контур" / "без контура";
- сохраняет PNG в assets/sprites_generated/;
- показывает окно-preview с несколькими спрайтами.

Использование:
    python tools/generate_sprites.py            # превью в окне
    python tools/generate_sprites.py --save     # сохранить PNG в assets/sprites_generated/
    python tools/generate_sprites.py --grid     # показать сетку пикселей
"""

"""
tools/generate_sprites.py — ... (docstring)
"""

import argparse
import pathlib
import sys

# Корень проекта в sys.path (чтобы работал import views/...)
ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pygame

from views.sprites import procedural as proc


SCALE = 10  # крупный масштаб для превью (пиксель = SCALE px)


def render_with_options(grid, scale: int = SCALE, outline: bool = True) -> pygame.Surface:
    """Рендерит ASCII-карту в Surface, опционально с внешним контуром.

    Использует базовую заливку; для контура поверх рисует внешнюю кайму.
    """
    h = len(grid)
    w = len(grid[0]) if grid else 0
    surf = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            color = proc._resolve_color(ch, {})
            pygame.draw.rect(surf, color, (x * scale, y * scale, scale, scale))
    if outline:
        proc._apply_outline(surf, grid, scale)
    return surf


def preview_sprites(sprites: dict, window_w: int = 1000, window_h: int = 700):
    """Показывает все спрайты рядом в одном окне (для сравнения)."""
    pygame.init()
    screen = pygame.display.set_mode((window_w, window_h))
    pygame.display.set_caption("Sprite preview")
    font = pygame.font.SysFont(None, 20)

    x = 10
    y = 10
    max_h = 0
    for name, surf in sprites.items():
        screen.blit(surf, (x, y))
        label = font.render(name, True, (255, 255, 255))
        screen.blit(label, (x, y + surf.get_height() + 4))
        x += surf.get_width() + 20
        max_h = max(max_h, surf.get_height())

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        pygame.display.flip()
    pygame.quit()


def save_sprites(sprites: dict, out_dir: str = "assets/sprites_generated"):
    """Сохраняет спрайты в PNG-файлы."""
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, surf in sprites.items():
        path = out / f"{name}.png"
        pygame.image.save(surf, str(path))
        print(f"saved: {path}")


def build_sprites(outline: bool = True) -> dict:
    """Собирает словарь спрайтов из ASCII-карт procedural."""
    return {
        "hero_idle": render_with_options(proc._HERO_IDLE, outline=outline),
        "hero_run1": render_with_options(proc._HERO_RUN_1, outline=outline),
        "hero_run2": render_with_options(proc._HERO_RUN_2, outline=outline),
        "walker": render_with_options(proc._WALKER_IDLE, outline=outline),
    }


def main():
    parser = argparse.ArgumentParser(description="Генератор спрайтов (отладка арта)")
    parser.add_argument("--save", action="store_true", help="сохранить PNG")
    parser.add_argument("--grid", action="store_true", help="показать сетку пикселей")
    parser.add_argument("--no-outline", action="store_true", help="без контура")
    args = parser.parse_args()

    sprites = build_sprites(outline=not args.no_outline)

    if args.save:
        save_sprites(sprites)
        return

    # показываем превью в окне
    pygame.init()
    preview_sprites(sprites)


if __name__ == "__main__":
    main()