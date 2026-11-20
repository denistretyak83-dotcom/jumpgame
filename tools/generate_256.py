"""
tools/generate_256.py — программный генератор героя на холсте 256x256.

Рисует Соник-подобного героя примитивами (эллипсы/полигоны/прямоугольники)
с тёмным контуром. Цель — отработать дизайн крупного детального спрайта
(256x256) ПАРАМЕТРИЧЕСКИ, до переноса в игру. Запуск:

    python tools/generate_256.py             # превью в окне
    python tools/generate_256.py --save      # сохранить assets/sprites_generated/hero_256.png
    python tools/generate_256.py --grid      # показать сетку 16px
"""

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pygame

SIZE = 256
OUTLINE = (10, 10, 10)     # чёрный контур
BLUE = (30, 90, 210)       # корпус
DARK_BLUE = (20, 60, 150)  # колючки/тень
SKIN = (240, 200, 160)     # морда/лицо
RED = (200, 30, 30)        # ботинки
DARK_RED = (140, 20, 20)
WHITE = (240, 240, 240)    # перчатки/носок ботинков
EYE = (20, 20, 20)         # глаз


def _ellipse(surf, cx, cy, rw, rh, color, width=0):
    """Эллипс с филлом (width=0) или ободком; рисует по центру."""
    rect = pygame.Rect(0, 0, rw * 2, rh * 2)
    rect.center = (cx, cy)
    pygame.draw.ellipse(surf, color, rect, width)


def _poly(surf, points, color):
    pygame.draw.polygon(surf, color, points)


def build_hero_256() -> pygame.Surface:
    surf = pygame.Surface((SIZE, SIZE), pygame.SRCALPHA)
    s = SIZE / 256.0

    def X(v): return int(v * s)

    # --- 1) ТРИ БОЛЬШИХ ЗАДНИХ ШИПА (загнуты назад/вверх) ---
    # каждый шип — тонкий вытянутый треугольник от верхнезадней части головы
    spines = [
        # (основание, остриё) — по часовой от задней стороны
        [(X(60), X(95)), (X(10), X(55)), (X(55), X(115))],   # нижний шип (влево-вниз)
        [(X(62), X(72)), (X(5), X(45)), (X(60), X(82))],     # средний шип
        [(X(75), X(45)), (X(35), X(8)), (X(95), X(45))],     # верхний шип (вверх-влево)
    ]
    for pts in spines:
        _poly(surf, pts, DARK_BLUE)

    # --- 2) ГОЛОВА (крупный синий круг, чуть выше/больше) ---
    head_cx, head_cy = X(150), X(105)
    head_rx, head_ry = X(62), X(58)
    _ellipse(surf, head_cx, head_cy, head_rx, head_ry, BLUE)

    # --- 3) МОРДА (светлая, вытянута вниз отдельным выступом) ---
    muzzle_cx, muzzle_cy = X(152), X(150)
    _ellipse(surf, muzzle_cx, muzzle_cy, X(40), X(34), SKIN)
    # нос (чёрный) на кончике морды
    _ellipse(surf, X(140), X(130), X(8), X(7), OUTLINE)

    # --- 4) ГЛАЗ (один крупный, на морде) ---
    _ellipse(surf, X(130), X(105), X(12), X(18), EYE)
    # белый блик глаза
    _ellipse(surf, X(127), X(99), X(4), X(5), WHITE)

    # --- 5) КОРПУС (синий, ниже) + белые перчатки ---
    _poly(surf, [
        (X(82), X(165)), (X(82), X(215)), (X(175), X(215)), (X(175), X(165)),
    ], BLUE)
    _ellipse(surf, X(76), X(185), X(20), X(28), WHITE)   # левая перчатка
    _ellipse(surf, X(182), X(185), X(20), X(28), WHITE)  # правая перчатка

    # --- 6) БОТИНКИ (красные, крупные, с белыми носками) ---
    _ellipse(surf, X(98), X(232), X(30), X(15), RED)
    _ellipse(surf, X(162), X(232), X(30), X(15), RED)
    _ellipse(surf, X(126), X(230), X(15), X(11), WHITE)  # левый носок (внешняя часть)
    _ellipse(surf, X(178), X(230), X(15), X(11), WHITE)  # правый носок

    # --- 7) КОНТУР (обводка головы и корпуса) ---
    pygame.draw.circle(surf, OUTLINE, (head_cx, head_cy), head_rx + 2, 4)
    pygame.draw.rect(surf, OUTLINE, (X(79), X(162), X(99), X(56)), 3)

    return surf


def show_grid(surf):
    """Рисует сетку 16px сверху (для понимания позиций)."""
    g = surf.copy()
    for i in range(0, SIZE + 1, 16):
        pygame.draw.line(g, (0, 255, 0), (i, 0), (i, SIZE), 1)
        pygame.draw.line(g, (0, 255, 0), (0, i), (SIZE, i), 1)
    return g


def main():
    parser = argparse.ArgumentParser(description="Генератор героя 256x256")
    parser.add_argument("--save", action="store_true", help="сохранить PNG")
    parser.add_argument("--grid", action="store_true", help="показать сетку")
    parser.add_argument("--preview", action="store_true", help="показать окно (по умолчанию save/печать)")
    args = parser.parse_args()

    pygame.init()
    surf = build_hero_256()
    if args.grid:
        surf = show_grid(surf)

    if args.save or not args.preview:
        out = pathlib.Path("assets/sprites_generated")
        out.mkdir(parents=True, exist_ok=True)
        path = out / "hero_256.png"
        pygame.image.save(surf, str(path))
        print(f"saved: {path.resolve()}")
        return

    # preview окно
    w = h = 300
    screen = pygame.display.set_mode((w, h))
    pygame.display.set_caption("Hero 256 preview")
    scaled = pygame.transform.scale(surf, (w, h))
    running = True
    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                running = False
        screen.fill((0, 0, 0))
        screen.blit(scaled, (0, 0))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()