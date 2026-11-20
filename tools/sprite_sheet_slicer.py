"""
====================================================================
 НАРЕЗКА SPRITE SHEET НА ОТДЕЛЬНЫЕ СПРАЙТЫ С ПОМОЩЬЮ PILLOW/PIL
====================================================================
Этот скрипт показывает, как разрезать спрайт-лист (изображение,
содержащее сетку из нескольких кадров/спрайтов) на отдельные
картинки и сохранить каждый спрайт в свой файл.
"""

from PIL import Image
import os

# ------------------------------------------------------------------
# Установка библиотеки:
#   pip install Pillow
# (Pillow — современный форк оригинальной библиотеки PIL)
# ------------------------------------------------------------------


def slice_sprite_sheet_by_grid(
    input_path: str,
    output_dir: str,
    cols: int = None,
    rows: int = None,
    sprite_w: int = None,
    sprite_h: int = None,
    prefix: str = "sprite",
    file_ext: str = "png",
    margin: int = 0,
    offset_x: int = 0,
    offset_y: int = 0,
):
    """
    Универсальная функция нарезки спрайт-листа.

    Можно указать ЛИБО сетку (cols x rows), ЛИБО размеры спрайта
    (sprite_w x sprite_h) — как удобнее.

    Args:
        input_path: путь к спрайт-листу
        output_dir: папка для сохранения результатов
        cols: число колонок (вариант А — нарезка по сетке)
        rows: число строк  (вариант А — нарезка по сетке)
        sprite_w: ширина одного спрайта в px (вариант Б)
        sprite_h: высота одного спрайта в px (вариант Б)
        prefix: префикс имён файлов (sprite_0.png, sprite_1.png, ...)
        file_ext: расширение сохраняемых файлов (png/jpg/...)
        margin: отступ между спрайтами в px (если они с зазорами)
        offset_x, offset_y: сдвиг сетки от левого верхнего угла листа
    """

    # 1) Загружаем спрайт-лист
    sheet = Image.open(input_path)

    # 2) Конвертируем в RGBA, чтобы корректно сохранить альфа-канал
    #    (прозрачность). Если фон у спрайтов непрозрачный — не обязательно.
    if sheet.mode != 'RGBA':
        sheet = sheet.convert('RGBA')

    sheet_w, sheet_h = sheet.size
    print(f"Спрайт-лист: {input_path}, размер: {sheet_w}x{sheet_h}")

    # ------------------------------------------------------------------
    # Определяем сетку одним из двух способов
    # ------------------------------------------------------------------
    if sprite_w is None and sprite_h is None and cols and rows:
        # ВАРИАНТ А: заданы только колонки и строки.
        # Размер спрайта вычисляем автоматически из размеров листа.
        sprite_w = (sheet_w - offset_x - margin * (cols - 1)) // cols
        sprite_h = (sheet_h - offset_y - margin * (rows - 1)) // rows
        print(f"Размер спрайта (вычислен по сетке): {sprite_w}x{sprite_h}")

    elif cols is None and rows is None and sprite_w and sprite_h:
        # ВАРИАНТ Б: заданы размеры спрайта.
        # Количество колонок и строк вычисляем автоматически.
        cols = (sheet_w - margin) // (sprite_w + margin)
        rows = (sheet_h - margin) // (sprite_h + margin)
        print(f"Колонок: {cols}, строк: {rows} (вычислено по размеру спрайта)")

    else:
        raise ValueError(
            "Задайте ЛИБО (cols, rows), ЛИБО (sprite_w, sprite_h), но не оба варианта."
        )

    # 3) Создаём папку для результата, если её ещё нет
    os.makedirs(output_dir, exist_ok=True)

    saved_files = []

    # ------------------------------------------------------------------
    # 4) Основной цикл нарезки: проходим по всем строкам и колонкам
    # ------------------------------------------------------------------
    frame_index = 0
    for row in range(rows):
        for col in range(cols):

            # Координаты левого верхнего угла текущего спрайта в листе
            left  = offset_x + col * (sprite_w + margin)
            upper = offset_y + row * (sprite_h + margin)
            right = left + sprite_w
            lower = upper + sprite_h

            # Контроль границ: если кадр выходит за лист — пропускаем
            if right > sheet_w or lower > sheet_h:
                print(f"  Пропуск кадра ({col},{row}) — выходит за границы листа")
                continue

            # Метод crop((left, upper, right, lower)) вырезает
            # прямоугольную область и возвращает НОВОЕ изображение,
            # исходный лист при этом не изменяется.
            frame = sheet.crop((left, upper, right, lower))

            # Сохраняем кадр в отдельный файл
            out_path = os.path.join(output_dir, f"{prefix}_{frame_index}.{file_ext}")
            frame.save(out_path)
            saved_files.append(out_path)

            print(f"  Спрайт #{frame_index}: {out_path} "
                  f"(x:{left}, y:{upper}, {sprite_w}x{sprite_h})")
            frame_index += 1

    print(f"\nИтого сохранено спрайтов: {len(saved_files)}")
    return saved_files


# ==================================================================
# ==================== ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ ========================
# ==================================================================

if __name__ == "__main__":

    # --- Пример 1: нарезка по СЕТКЕ (3 колонки x 2 строки) ---
    slice_sprite_sheet_by_grid(
        input_path="sprite_sheet.png",   # например 192x128 px
        output_dir="sprites_grid",
        cols=3, rows=2,                  # сетка 3x2 = 6 спрайтов
        prefix="char",                   # имена char_0.png ... char_5.png
    )

    # --- Пример 2: нарезка по РАЗМЕРУ спрайта (64x64) ---
    slice_sprite_sheet_by_grid(
        input_path="sprite_sheet.png",
        output_dir="sprites_size",
        sprite_w=64, sprite_h=64,        # размер каждого кадра
        prefix="frame",
    )

    # --- Пример 3: нарезка с ОТСТУПАМИ и СДВИГОМ сетки ---
    # Полезно, когда спрайты на листе разделены рамками/отступами.
    slice_sprite_sheet_by_grid(
        input_path="sprite_sheet_with_margins.png",
        output_dir="sprites_margins",
        sprite_w=64, sprite_h=64,
        margin=4,                        # 4px зазор между спрайтами
        offset_x=10, offset_y=10,        # сетка сдвинута на 10px от угла
        prefix="tile",
    )
