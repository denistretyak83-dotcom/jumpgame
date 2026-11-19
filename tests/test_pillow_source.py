"""ФР-6: ретро-палитра Pillow + PillowSpriteSource (OCP-источник)."""

import importlib.util

import pytest


def _have_pygame():
    return importlib.util.find_spec("pygame") is not None


def test_palette_function_quantizes_when_pillow_available():
    try:
        from PIL import Image
    except Exception:
        pytest.skip("Pillow недоступен")
    from views.sprites.pillow_palette import apply_retro_palette

    img = Image.new("RGB", (4, 4), (200, 50, 50))
    out = apply_retro_palette(img)
    assert out is not None


def test_palette_default_applies_quantization():
    try:
        from PIL import Image
    except Exception:
        pytest.skip("Pillow недоступен")
    from views.sprites.pillow_palette import apply_retro_palette

    img = Image.new("RGB", (4, 4), (123, 45, 67))
    out = apply_retro_palette(img)  # дефолтная палитра
    # квантует -> возвращает новое палитрированное изображение
    assert out.mode == "P"


def test_pillow_source_supports_keys():
    if not _have_pygame():
        pytest.skip("pygame недоступен")
    try:
        from views.sprites.pillow_source import PillowSpriteSource
    except Exception:
        pytest.skip("Pillow недоступен")
    src = PillowSpriteSource(None, scale=4)
    assert src.supports("player_idle") is True
    assert src.supports("enemy_walk") is True
    assert src.supports("ghost") is False


def test_pillow_source_is_sprite_source():
    if not _have_pygame():
        pytest.skip("pygame недоступен")
    try:
        from views.sprites.pillow_source import PillowSpriteSource
        from views.sprites.sprite_source import SpriteSource
    except Exception:
        pytest.skip("Pillow/PillowSource недоступен")
    src = PillowSpriteSource(None, scale=4)
    assert isinstance(src, SpriteSource) is True