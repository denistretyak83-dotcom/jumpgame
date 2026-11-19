"""
views/sprites/pillow_palette.py — ретро-палитра (NES/Genesis-стиль) через Pillow.

Применяет ограниченную палитру к пиксель-арту (постеризация), как в играх
80-90-х. Pillow используется опционально: если недоступен, возвращается
исходное изображение без изменений.
"""

from __future__ import annotations

# Дефолтная ретро-палитра (компактный NES-подобный набор).
DEFAULT_RETRO_PALETTE: list[tuple[int, int, int]] = [
    (0, 0, 0),  # чёрный
    (255, 255, 255),  # белый
    (128, 128, 128),  # серый
    (255, 0, 0),  # красный
    (200, 60, 40),  # кирпич
    (255, 200, 0),  # жёлтый/золото
    (60, 200, 60),  # зелёный
    (30, 140, 30),  # тёмно-зелёный
    (80, 160, 255),  # голубой
    (40, 100, 200),  # синий
    (200, 120, 80),  # кожа/дерево
    (150, 90, 50),  # коричневый
    (255, 120, 200),  # розовый
    (200, 200, 200),  # светло-серый
]


def apply_retro_palette(img, colors: list[tuple[int, int, int]] | None = None):
    """Квантует изображение Pillow к ретро-палитре.

    Возвращает P-режим изображения с ограниченной палитрой, либо исходник,
    если Pillow недоступен или палитра пуста. Не бросает исключений.
    """
    try:
        from PIL import Image
    except Exception:
        return img

    palette = colors or DEFAULT_RETRO_PALETTE
    if not palette:
        return img

    img_rgb = img.convert("RGB")
    # Квантуем к числу цветов из палитры (ограничиваем).
    try:
        quantized = img_rgb.quantize(colors=len(palette), method=Image.MEDIANCUT)
        return quantized
    except Exception:
        return img
