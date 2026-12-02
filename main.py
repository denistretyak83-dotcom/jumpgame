"""Точка входа приложения — Composition Root (DIP, шаг 4).

Единственное место создания ВСЕХ внешних зависимостей инфраструктуры:
Settings, GameLogger, pygame-окно, рендер, ресурсы, звук, фабрика мира.
Game получает их через services (DIP) и больше ничего не создаёт сам.
"""

import pathlib

import pygame

from audio.sound_manager import SoundManager
from core.asset_loader import AssetLoader
from core.config import Settings  # класс, а не глобальный экземпляр
from core.game import Game
from core.logger import GameLogger
from models.factory import WorldFactory
from views.renderer import Renderer
from views.sprite_cache import SpriteCache
from views.view_factory import ViewFactory


def _make_coin_icon(screen_conf, assets_conf):
    """Небольшой помощник: пиксельная иконка монеты (вынесена из Game)."""
    icon = pygame.Surface((16, 16), pygame.SRCALPHA)
    pygame.draw.circle(icon, (255, 200, 0), (8, 8), 7)
    pygame.draw.circle(icon, (255, 240, 100), (6, 6), 4)
    return icon


def build_services(settings, logger, root_dir):
    """Собрать все внешние зависимости игры (Composition Root)."""
    root = pathlib.Path(root_dir)

    # --- Ресурсы и звук (группа связанности) ---
    asset_loader = AssetLoader(str(root), settings)
    sounds = SoundManager(asset_loader.sounds_abs)

    # --- Окно ---
    screen = pygame.display.set_mode((settings.screen.width, settings.screen.height))
    pygame.display.set_caption(settings.screen.caption)

    # --- View-слой (группа: screen/sprite_cache/coin_icon/renderer) ---
    sprite_cache = SpriteCache(asset_loader, settings)
    # ФР-6: опциональный Pillow-источник (ретро-арт), если Pillow установлен.
    try:
        from views.sprites.pillow_source import PillowSpriteSource

        sprite_cache.register_source("pillow", PillowSpriteSource(settings, scale=4))
    except Exception:
        pass  # Pillow недоступен — просто нет такого источника

    # ШАГ D: procedural-графика (генератор спрайтов 90-х).
    # Включить через settings.game.sprite_source ("procedural"|"png").
    _source_name = getattr(getattr(settings, "game", None), "sprite_source", "png")
    if _source_name == "procedural":
        from views.sprites.procedural import ProceduralSpriteSource

        sprite_cache.register_source("procedural", ProceduralSpriteSource(settings, scale=2))
        sprite_cache.set_default_source("procedural")
    elif _source_name == "pillow":
        try:
            from views.sprites.pillow_source import PillowSpriteSource

            sprite_cache.register_source("pillow", PillowSpriteSource(settings, scale=4))
            sprite_cache.set_default_source("pillow")
        except Exception:
            # Pillow недоступен — остаёмся на png
            pass

    font = asset_loader.get_font(settings.assets.font_size)
    small_font = asset_loader.get_font(settings.assets.small_font_size)
    coin_icon = _make_coin_icon(settings.screen, settings.assets)
    registry = ViewFactory(sprite_cache).build_default_registry()
    renderer = Renderer(
        screen,
        sprite_cache,
        coin_icon,
        font,
        small_font,
        settings,
        view_registry=registry,
    )

    # --- Фабрика мира ---
    world_factory = WorldFactory(asset_loader, settings)

    return {
        "asset_loader": asset_loader,
        "sounds": sounds,
        "screen": screen,
        "sprite_cache": sprite_cache,
        "coin_icon": coin_icon,
        "renderer": renderer,
        "world_factory": world_factory,
        "font": font,              # ← добавить
        "small_font": small_font,  # ← добавить
    }


def main():
    pygame.init()

    # 1) Конфигурация приложения (читает settings.json)
    settings = Settings()

    # 2) Логгер — с настройками ротации из конфига
    logger = GameLogger(config=settings.logging)

    # 3) Composition Root: собрать внешние зависимости
    root_dir = str(pathlib.Path(__file__).resolve().parent)
    services = build_services(settings, logger, root_dir)

    # 4) Игра получает всё через services (DIP); config/logger тоже инжектируются
    # 4.1) Реестр игр: регистрируем классику (пока одна игра).
    from core.game_registry import GameRegistry
    from core.game import Game

    registry = GameRegistry()

    def _make_classic() -> Game:
        # Каждый запуск создаёт свежий Game с теми же services (DIP).
        # (Можно передавать копию services; сами сервисы переиспользуемы.)
        return Game(config=settings, logger=logger, root_dir=root_dir, services=services)

    registry.register("classic", _make_classic, name="Classic Platformer")

    # 4.2) Диспетчер + меню: переключение платформеров (Фаза A).
    from core.game_dispatcher import GameDispatcher

    font = services["font"]
    small_font = services["small_font"]

    dispatcher = GameDispatcher(
        registry=registry,
        screen=services["screen"],
        font=font,
        small_font=small_font,
    )
    dispatcher.run()

    pygame.quit()
    return 0


if __name__ == "__main__":
    main()
