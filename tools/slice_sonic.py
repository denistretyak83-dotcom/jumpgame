#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
slice_sonic.py
==============
Разрезчик спрайт-листа "Sonic_sprites.png" (256x256) на отдельные спрайты.

Принцип работы
--------------
Вместо грубой равномерной сетки здесь используется ЯВНЫЙ словарь
прямоугольных координат (BOX-CUT) для КАЖДОГО кадра. Координаты получены
в результате попиксельного анализа (связные области) реального листа и НЕ
режут спрайты: каждая рамка ровно обводит одного персонажа в одной позе.

Спрайты, наложенные по вертикали (верх/низ в одном «видимом» ряду),
НЕ склеиваются — для каждого задан свой прямоугольник.

Координаты задаются как (left, top, right, bottom) включительно.

Использование
-------------
    python slice_sonic.py                     # вход по умолчанию Sonic_sprites.png
    python slice_sonic.py -i sheet.png -o ./out
    python slice_sonic.py --input a.png --out out

Выход:
    out/<state>_<index>.png
"""

import argparse
import os
import sys
from collections import deque
from PIL import Image

# ---------------------------------------------------------------------------
# ЯВНЫЙ словарь прямоугольников кадров (BOX-CUT).
#   ключ — имя состояния, значение — список кадров (left, top, right, bottom).
#
# Замечания по структуре листа (уточнено по пиксельному анализу):
#   • пары run / spin_ball наложены по вертикали и разведены в разные кадры;
#   • широкие кадры jump (2 шт.) лежат над кадрами death;
#   • остальные позы (idle/sprint/crouch/landing) распределены по рядам листа.
# Пользователь может свободно править координаты и описания ниже.
# ---------------------------------------------------------------------------
FRAMES = {
    "idle": [
        (  1,  2, 29, 40), ( 32,  2, 60, 40), ( 64,  1, 91, 40), ( 94,  1,121, 40),
        (124,  1,151, 40), (154,  1,181, 40), (182,205,209,243), (212,206,240,243),
    ],
    "sprint": [
        (183,  2,212, 40), (  1,121, 31,155), ( 34,119, 66,155),
        ( 69,119,100,154), (209,118,247,157),
    ],
    "crouch": [
        (216, 13,246, 40),
    ],
    "run": [
        (  1, 43, 39, 81), ( 42, 43, 80, 81), ( 83, 43,119, 81), (123, 43,160, 81),
        (170, 42,205, 87), (207, 47,242, 87),
    ],
    "spin_ball": [
        (  1, 84, 32,115), ( 35, 84, 66,115), ( 69, 84,100,115), (103, 84,134,115),
        (137, 84,168,115), (170, 89,194,115),
        (  1,202, 30,228), ( 32,202, 60,228), ( 62,202, 90,228), ( 92,202,120,228),
        (122,202,150,228), (152,202,180,228),
    ],
    "jump": [
        (103,124,154,151), (156,125,207,152),
    ],
    "death": [
        (122,161,151,200), (190,161,219,200),
    ],
    "landing": [
        (  1,158, 40,200), ( 42,158, 81,198), ( 83,160,120,199), (153,160,188,199),
    ],
}

# ---------------------------------------------------------------------------
# Редактируемые пользователем описания состояний.
# ---------------------------------------------------------------------------
STATE_INFO = {
    "idle":      "Стоячее состояние / бездействие (Sonic стоит на месте).",
    "sprint":    "Спринт / быстрый бег с широкой постановкой ног.",
    "crouch":    "Присед перед вращением (сворачивание в шар).",
    "run":       "Бег (верхняя анимация пары верх/низ).",
    "spin_ball": "Шар-снаряд при Spin Attack (свёрнутый Sonic).",
    "jump":      "Прыжок в воздухе, руки и ноги раскинуты в стороны.",
    "death":     "Падение / смерть Sonic'а.",
    "landing":   "Приземление после прыжка.",
}


def load_image(path):
    with Image.open(path) as im:
        return im.convert("RGBA")


def clamp_box(box, w, h):
    l, t, r, b = box
    l = max(0, int(l)); t = max(0, int(t))
    r = min(w - 1, int(r)); b = min(h - 1, int(b))
    if r < l or b < t:
        raise ValueError(f"Неверная рамка (выход за границы): {box}")
    return (l, t, r, b)


def count_figures(spr):
    """8-связный подсчёт непрозрачных фигур внутри кадра -> (n_figures, [sizes])."""
    mask = np.asarray(spr.getchannel("A"), dtype=bool)
    if not mask.any():
        return 0, []
    H, W = mask.shape
    seen = np.zeros((H, W), bool)
    sizes = []
    for y in range(H):
        for x in range(W):
            if mask[y, x] and not seen[y, x]:
                q = deque([(y, x)]); seen[y, x] = True; cnt = 0
                while q:
                    cy, cx = q.popleft(); cnt += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = True; q.append((ny, nx))
                sizes.append(cnt)
    return len(sizes), sorted(sizes, reverse=True)


def main():
    ap = argparse.ArgumentParser(
        description="Разрезает спрайт-лист Sonic на отдельные спрайты по явным рамкам.")
    ap.add_argument("-i", "--input", default="Sonic_sprites.png",
                    help="Входной PNG-спрайт-лист (по умолчанию Sonic_sprites.png).")
    ap.add_argument("-o", "--out", default="out",
                    help="Каталог для вырезанных спрайтов (по умолчанию out).")
    ap.add_argument("--no-verify", action="store_true",
                    help="Не выполнять проверку числа фигур в кадре.")
    args = ap.parse_args()

    if not os.path.exists(args.input):
        sys.exit(f"ОШИБКА: входной файл не найден: {args.input}")
    os.makedirs(args.out, exist_ok=True)

    img = load_image(args.input)
    w, h = img.size
    print(f"Лист: {w}x{h}  |  Кадров: {sum(len(v) for v in FRAMES.values())}")

    saved = 0
    for state, boxes in FRAMES.items():
        for idx, raw in enumerate(boxes):
            box = clamp_box(raw, w, h)
            spr = img.crop((box[0], box[1], box[2] + 1, box[3] + 1))
            out_path = os.path.join(args.out, f"{state}_{idx}.png")

            if not args.no_verify:
                n, sizes = count_figures(spr)
                if n > 1:
                    print(f"  [!] {state}_{idx}: {n} фигур (sizes={sizes}) — "
                          f"возможно склейка верх/низ или шум. Проверьте {box}.")

            spr.save(out_path)
            saved += 1
            print(f"  {state}_{idx:<10} -> {box}")

    print(f"\nГотово: сохранено файлов: {saved}")


if __name__ == "__main__":
    import numpy as np  # подключаем numpy только при реальном запуске
    main()
