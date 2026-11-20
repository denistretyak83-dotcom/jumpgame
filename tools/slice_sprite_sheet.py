#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
slice_sprite_sheet.py — полностью автономный скрипт для разрезания спрайт-листов.

Автор: автоматический агент
Описание:
    Скрипт принимает на вход изображение со спрайт-листом (спрайты,
    выровненные по рядам) и автоматически разрезает его на отдельные
    спрайты, сохраняя их в указанную выходную папку.

    Алгоритм:
      1. Определяет фоновый цвет (или берёт заданный).
      2. Делит изображение на горизонтальные ряды по количеству сегментов
         пикселей в строке.
      3. Внутри каждого ряда делит содержимое на отдельные кадры (спрайты)
         по вертикальным "прозрачным" разрывам.
      4. Сохраняет каждый спрайт отдельным PNG-файлом.

Запуск через командную строку:
    python slice_sprite_sheet.py input.png
    python slice_sprite_sheet.py input.png -o output_folder
    python slice_sprite_sheet.py input.png -b "#ffffff" --show-grid

Зависимости: Pillow, numpy.
"""

import os
import sys
import argparse

# ---------------------------------------------------------------------------
# Проверка наличия зависимостей с понятным сообщением
# ---------------------------------------------------------------------------
def _check_dependencies():
    """Проверяет доступность Pillow и numpy. Возвращает True/False."""
    missing = []
    try:
        import PIL  # noqa: F401
    except ImportError:
        missing.append("Pillow")
    try:
        import numpy  # noqa: F401
    except ImportError:
        missing.append("numpy")
    if missing:
        print("ОШИБКА: не установлены необходимые зависимости: "
              + ", ".join(missing))
        print("Установите их через pip:")
        print("    pip install pillow numpy")
        print('Или (под Linux/macOS): python3 -m pip install pillow numpy')
        return False
    return True


try:
    from PIL import Image, ImageDraw
    import numpy as np
except ImportError:
    # Мягкое сообщение: в main() проверим повторно и выйдем с кодом ошибки
    Image = None
    np = None


# ---------------------------------------------------------------------------
# Вспомогательные функции парсинга цветов
# ---------------------------------------------------------------------------
def parse_color(text):
    """
    Преобразует строку (hex "#RRGGBB" или "RRGGBB" или "R,G,B") в кортеж (R,G,B).

    Возвращает None, если строку не удалось распознать.
    """
    if text is None:
        return None
    t = text.strip()
    if t.startswith("#"):
        t = t[1:]
    # hex вида RRGGBB или RRGGBBAA
    if len(t) in (6, 8):
        try:
            return tuple(int(t[i:i + 2], 16) for i in range(0, 6, 2)) +                    ((int(t[6:8], 16),) if len(t) == 8 else ())
        except ValueError:
            pass
    # строка вида "R,G,B"
    parts = t.split(",")
    if len(parts) == 3 or len(parts) == 4:
        try:
            return tuple(int(p.strip()) for p in parts)
        except ValueError:
            pass
    return None


# ---------------------------------------------------------------------------
# Основная функция анализа и нарезки
# ---------------------------------------------------------------------------
def analyze_and_slice(src, out_dir="output", bg_color=None,
                      band_min_segments=2, dist_thresh=40,
                      col_gap_thresh=0.98, soft_split_thresh=0.45,
                      min_frame_width=6, max_frame_width=60):
    """
    Анализирует изображение и разрезает его на отдельные спрайты.

    Параметры:
        src: путь к входному изображению.
        out_dir: папка для сохранения результатов.
        bg_color: кортеж (R,G,B) фона. Если None — определяется автоматически
                  (берётся самый частый цвет изображения).
        band_min_segments: минимальное число сегментов в строке, чтобы
                           считать строку "содержательной".
        dist_thresh: порог расстояния RGB-разности для определения фона.
        col_gap_thresh: доля пустых пикселей в колонке, при которой колонка
                        считается разделителем кадров.
        soft_split_thresh: порог для "мягкого" разделения слишком широких кадров.
        min_frame_width: минимальная ширина кадра (пикселей).
        max_frame_width: максимальная ширина кадра; более широкие разрезаются.

    Возвращает:
        (structure, n) — список структуры рядов и общее число спрайтов.
    """
    # Открываем изображение и приводим его к формату RGBA.
    img = Image.open(src).convert("RGBA")
    a = np.array(img).astype(int)
    H, W = a.shape[:2]

    # Автоопределение фонового цвета, если не задан.
    if bg_color is None:
        colors, counts = np.unique(a.reshape(-1, 4), axis=0, return_counts=True)
        bg_color = colors[np.argmax(counts)]
    # Преобразуем фон в формат RGBA (4 канала), если задан как RGB.
    bg = np.array(bg_color)
    if bg.ndim == 1 and bg.shape[0] == 3:
        bg = np.append(bg, 255)

    # Расстояние каждого пикселя от фона.
    dist = np.sqrt(((a - bg) ** 2).sum(-1))
    content = ~(dist < dist_thresh)

    # Количество непрерывных сегментов пикселей в строке.
    def seg_count(row):
        return int(np.sum(row[1:] & ~row[:-1])) + (1 if row[0] else 0)

    rows_seg = np.array([seg_count(content[r]) for r in range(H)])
    content_row = rows_seg >= band_min_segments

    # Выделяем горизонтальные ряды (полосы).
    bands, r = [], 0
    while r < H:
        if content_row[r]:
            start = r
            while r < H and content_row[r]:
                r += 1
            bands.append((start, r - 1))
        else:
            r += 1

    def split_frames(top, bottom):
        """Делит заданную полосу на отдельные кадры по вертикали."""
        col_frac_empty = (~content[top:bottom + 1, :]).mean(axis=0)

        def runs_of(thresh):
            """Находит вертикальные прогоны колонок с долей контента >= thresh."""
            cols = col_frac_empty < thresh
            runs, inf = [], False
            for c in range(W):
                if cols[c]:
                    if not inf:
                        s, inf = c, True
                elif inf:
                    runs.append((s, c - 1)); inf = False
            if inf:
                runs.append((s, W - 1))
            return runs

        frames = []
        for left, right in runs_of(col_gap_thresh):
            w = right - left + 1
            if w < min_frame_width:
                continue
            if w <= max_frame_width:
                frames.append((left, right)); continue
            # Слишком широкий кадр — пробуем мягко разделить.
            sub = [(a, b) for a, b in runs_of(soft_split_thresh)
                   if not (b < left or a > right)]
            sub = [(max(a, left), min(b, right)) for a, b in sub]
            sub = [(a, b) for a, b in sub if (b - a + 1) >= min_frame_width]
            frames.extend(sub if sub else [(left, right)])
        return frames

    structure, n = [], 0
    for bi, (top, bottom) in enumerate(bands):
        frames = split_frames(top, bottom)
        structure.append({"band": bi, "rows": (top, bottom), "frames": frames})
        for fi, (left, right) in enumerate(frames):
            n += 1
            img.crop((left, top, right + 1, bottom + 1)).save(
                f"{out_dir}/row{bi:02d}_frame{fi:02d}.png")
    return structure, n


# ---------------------------------------------------------------------------
# Генерация PNG с наложенной сеткой для визуальной проверки разрезов
# ---------------------------------------------------------------------------
def save_grid_overlay(src, structure, out_path="grid_overlay.png"):
    """Рисует сетку рядов и кадров поверх изображения и сохраняет PNG."""
    img = Image.open(src).convert("RGBA")
    overlay = img.convert("RGB")
    draw = ImageDraw.Draw(overlay, "RGBA")

    # Цвета: ряды — красным, кадры — зелёным/синим.
    for bi, band in enumerate(structure):
        top, bottom = band["rows"]
        draw.line([(0, top), (overlay.width, top)], fill=(255, 0, 0, 220), width=2)
        draw.line([(0, bottom + 1), (overlay.width, bottom + 1)],
                  fill=(255, 0, 0, 220), width=2)
        for fi, (left, right) in enumerate(band["frames"]):
            color = (0, 200, 0, 200) if fi % 2 == 0 else (0, 90, 255, 200)
            draw.rectangle([left, top, right, bottom], outline=color, width=1)
    overlay.save(out_path)


# ---------------------------------------------------------------------------
# Функция main + разбор аргументов командной строки
# ---------------------------------------------------------------------------
def main(argv=None):
    """Точка входа при запуске скрипта из командной строки."""
    parser = argparse.ArgumentParser(
        prog="slice_sprite_sheet.py",
        description="Разрезает спрайт-лист на отдельные спрайты.")
    parser.add_argument("input", help="Путь к входному PNG-изображению")
    parser.add_argument("-o", "--out", default="output",
                        help="Выходная папка (по умолчанию 'output')")
    parser.add_argument("-b", "--bg", default=None,
                        help="Фоновый цвет: '#RRGGBB', 'R,G,B' или 'RRGGBB' "
                             "(по умолчанию определяется автоматически)")
    parser.add_argument("--max-frame-width", type=int, default=60,
                        help="Максимальная ширина кадра; более широкие "
                             "дополнительно разрезаются (по умолчанию 60)")
    parser.add_argument("--show-grid", action="store_true",
                        help="Дополнительно сохранить PNG с наложенной сеткой "
                             "разрезов для проверки")
    args = parser.parse_args(argv)

    # Проверка зависимостей.
    if not _check_dependencies():
        return 1

    # Проверка существования входного файла.
    if not os.path.exists(args.input):
        print(f"ОШИБКА: файл '{args.input}' не найден.")
        return 1

    # Парсинг фонового цвета.
    bg = parse_color(args.bg)
    if args.bg is not None and bg is None:
        print(f"ОШИБКА: не удалось распознать цвет фона: '{args.bg}'")
        print("Используйте формат '#RRGGBB', 'R,G,B' или 'RRGGBB'.")
        return 1

    # Создаём выходную папку.
    os.makedirs(args.out, exist_ok=True)

    # Запускаем нарезку.
    try:
        structure, total = analyze_and_slice(
            args.input,
            out_dir=args.out,
            bg_color=bg,
            max_frame_width=args.max_frame_width,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"ОШИБКА при обработке изображения: {exc}")
        return 1

    # Печатаем сводку.
    print(f"Входной файл: {args.input}")
    print(f"Выходная папка: {args.out}")
    print(f"Найдено рядов: {len(structure)}")
    for band in structure:
        print(f"  Ряд {band['band']:02d} (строки {band['rows'][0]}-"
              f"{band['rows'][1]}): {len(band['frames'])} кадров")
    print(f"Итого сохранено спрайтов: {total}")

    # Сохранение PNG с сеткой (опционально).
    if args.show_grid:
        overlay_path = os.path.join(args.out, "grid_overlay.png")
        save_grid_overlay(args.input, structure, overlay_path)
        print(f"Сетка разрезов сохранена: {overlay_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
