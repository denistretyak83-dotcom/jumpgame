"""Game -- Orchestrator: main loop, state, and MVC wiring."""

import pathlib

import pygame

from audio.audio_listener import attach_audio_listener
from audio.sound_manager import SoundManager
from controllers.player_controller import PlayerController
from core.asset_loader import AssetLoader
from core.camera import ParallaxCamera
from core.config import Settings
from core.context import GameContext
from core.event_bus import EventBus, GameEvents
from core.game_over_handler import GameOverHandler
from core.game_services import LifeManager, RespawnService, ScoreManager
from core.gameplay import CollisionDirector
from core.level_flow import LevelFlow
from core.level_transition import LevelTransition
from core.logger import GameLogger
from core.player_flow import PlayerFlow
from core.state_manager import GameState, StateManager
from levels.level_manager import LevelManager
from models.collision_system import CollisionSystem
from models.factory import WorldFactory
from models.player import Player
from views.render_state import RenderState
from views.renderer import Renderer
from views.sprite_cache import SpriteCache
from views.view_factory import ViewFactory


class Game:
    # Контракт services (DIP, шаг 4):
    #  - renderer, screen, sprite_cache, coin_icon передаются ТОЛЬКО вместе;
    #  - asset_loader + sounds — тоже вместе;
    #  - world_factory, player_flow, level_transition, collision_director,
    #    game_over_handler — по отдельности.
    def __init__(self, config=None, logger=None, root_dir=None, services=None):
        if root_dir is None:
            root_dir = str(pathlib.Path(__file__).resolve().parent.parent)
        self.root = pathlib.Path(root_dir)
        self.config = config or Settings()
        services = services or {}  # DI-словарь (DIP, шаг 4): подстановка зависимостей

        # DI: логгер инжектируется; создаётся из settings.logging, если не передан (R3)
        self.logger = logger or GameLogger(config=self.config.logging)

        # --- Core Systems ---
        self.event_bus = EventBus()
        self.state = StateManager()
        self.camera = ParallaxCamera(
            screen_width=self.config.screen.width,
            screen_height=self.config.screen.height,
        )

        self.logger.attach(
            self.event_bus,
            extra={
                GameEvents.PLAYER_DIED: ("Player", "Player died"),
                GameEvents.LEVEL_WON: ("Game", "Level won"),
                GameEvents.COIN_COLLECTED: ("Game", "Coin collected, total -> {0}"),
                GameEvents.GAME_OVER: ("Game", "GAME OVER"),
            },
        )

        # --- Assets & Audio (группа связанности: через services, иначе — по умолчанию) ---
        self.assets = services.get("asset_loader") or AssetLoader(str(self.root), self.config)
        self.sounds = services.get("sounds") or SoundManager(self.assets.sounds_abs)

        self.controller = PlayerController()
        attach_audio_listener(self.event_bus, self.sounds)

        # --- Screen & Renderer (группа: screen/sprite_cache/coin_icon/renderer) ---
        if services.get("renderer") is not None:
            self.screen = services["screen"]
            self.sprite_cache = services["sprite_cache"]
            self.coin_icon = services["coin_icon"]
            self.renderer = services["renderer"]
        else:
            self.screen = pygame.display.set_mode(
                (self.config.screen.width, self.config.screen.height)
            )
            pygame.display.set_caption(self.config.screen.caption)
            self.sprite_cache = SpriteCache(self.assets, self.config)
            self.coin_icon = self._make_coin_icon()
            self.font = self.assets.get_font(self.config.assets.font_size)
            self.small_font = self.assets.get_font(self.config.assets.small_font_size)
            self.renderer = Renderer(
                self.screen,
                self.sprite_cache,
                self.coin_icon,
                self.font,
                self.small_font,
                self.config,
            )
            # Фаза 9: реестр вью строит ViewFactory (изоляция от Game).
            self.renderer.set_view_registry(ViewFactory(self.sprite_cache).build_default_registry())

        self.clock = pygame.time.Clock()

        # ██ R6: единая система коллизий (все проверки за один проход)
        self.collision_system = CollisionSystem(
            screen_height=self.config.screen.height,
            fall_buffer=self.config.collision.fall_buffer,
        )

        # --- Factories ---
        self.world_factory = services.get("world_factory") or WorldFactory(self.assets, self.config)
        self.respawn_service = RespawnService(self.world_factory)

        # --- Level Management ---
        self.level_manager = LevelManager(
            self.root,
            entity_factories=self.world_factory.entity_factories(),
        )

        # --- Level Flow (декомпозиция игры, Фаза 3) ---
        self.level_flow = LevelFlow(
            level_manager=self.level_manager,
            world_factory=self.world_factory,
            event_bus=self.event_bus,
            renderer=self.renderer,
            camera=self.camera,
            sounds=self.sounds,
        )
        # НОВОЕ: LevelTransition (SRP). DIP: подменить можно через services.
        self.level_transition = services.get("level_transition") or LevelTransition(
            level_manager=self.level_manager,
            level_flow=self.level_flow,
        )
        self.life_manager = LifeManager(self.config.game.lives, self.event_bus)
        self.score_manager = ScoreManager(self.event_bus)

        # --- Game State Vars ---
        self.frame_count = 0
        self.won = False
        self.back_to_menu = False   # True -> Game.run() вернёт "menu"
        self.enemies = []

        # --- Полиморфизм: единый список сущностей ---
        self.entities = []
        self.player: Player | None = None
        self.player_view = None
        # PlayerFlow (SRP). DIP: подменить можно через services.
        self.player_flow = services.get("player_flow") or PlayerFlow(
            world_factory=self.world_factory,
            life_manager=self.life_manager,
            event_bus=self.event_bus,
        )

        # --- Gameplay: обработка коллизий. DIP: подменить можно через services. ---
        collision_director = services.get("collision_director")
        self.collision_director = collision_director or CollisionDirector(
            collision_system=self.collision_system,
            score_manager=self.score_manager,
            event_bus=self.event_bus,
            sounds=self.sounds,
            state=self.state,
        )

        # --- GameMode: DIP. Из services берётся готовый режим; иначе -- классика. ---
        game_mode = services.get("game_mode")
        if game_mode is not None:
            self.game_mode = game_mode
        else:
            from core.game_mode import ClassicMode
            self.game_mode = ClassicMode(self.collision_director)
        # Совместимость: Game продолжает видеть won через атрибут collision_director
        # у ClassicMode (прокси). Оставляем self.collision_director ссылкой на внутренний
        # директор для старых мест чтения .won (см. _draw/_load_level).

        # --- GameOverHandler (SRP). DIP: при инъекции пере-устанавливаем колбэк ---
        game_over_handler = services.get("game_over_handler")
        if game_over_handler is not None:
            game_over_handler.set_reset_callback(self.reset_run_state)
            self.game_over_handler = game_over_handler
        else:
            self.game_over_handler = GameOverHandler(
                config=self.config,
                event_bus=self.event_bus,
                reset_run_state=self.reset_run_state,
            )

        # Initialize
        self.reset_run_state()

    def _make_coin_icon(self):
        icon = pygame.Surface((16, 16), pygame.SRCALPHA)
        pygame.draw.circle(icon, (255, 200, 0), (8, 8), 7)
        pygame.draw.circle(icon, (255, 240, 100), (6, 6), 4)
        return icon

    @property
    def won_state(self) -> bool:
        """Актуальный флаг победы -- читаем из активного game_modes."""
        return getattr(self.game_mode, "won", False)

    @won_state.setter
    def won_state(self, value: bool) -> None:
        setattr(self.game_mode, "won", value)

    @property
    def current_level_name(self):
        # источник правды — в LevelTransition; если его нет (ранняя инициализация),
        # возвращаем внутренний кэш
        if hasattr(self, "_level_transition_cache"):
            return self._level_transition_cache
        return self.level_transition.current_level_name

    @current_level_name.setter
    def current_level_name(self, value):
        # Если level_transition ещё не создан, кэшируем во временный атрибут.
        # Как только он появится в __init__, синхронизируем.
        if not hasattr(self, "level_transition"):
            self._level_transition_cache = value
            return
        self.level_transition.current_level_name = value
        self._level_transition_cache = value

    # --- Helpers ---
    def _process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                # ESC возвращает в меню (не завершает приложение)
                self.back_to_menu = True
                return False
        return True
    # --------------------------------------------------------------
    def _update(self, dt):
        keys = pygame.key.get_pressed()

        # 1. Состояния конца игры + рестарт
        if self.state.has_ended():
            if self.state.current is GameState.WON:
                # Победа (флаг достигнут): сначала пробуем перейти на следующий
                # уровень через next_level (J2). Если переход выполнен — играем дальше.
                if self._advance_to_next_level():
                    return
                # Следующего уровня нет (это последний уровень каталога):
                # здесь обрабатываем рестарт по R; иначе остаёмся на экране победы.
                if keys[pygame.K_r]:
                    self.reset_run_state()
                    return
                return
            # GAME_OVER: рестарт по R или фейд — делегировано GameOverHandler
            if self.game_over_handler.update(dt, keys):
                return
            return

        if not self.state.is_playing():
            return

        # Продвигаем анимации View-слоя каждый кадр
        self.sprite_cache.update(dt)

        # 2. Смерть игрока
        if self.player is None:
            return
        if self.player.is_dead:
            # True -> жизни закончились -> game over; False -> респавн; None -> смерть длится
            death_result = self.player_flow.update_death(dt)
            if death_result is True:
                self.game_over_handler.start()
                self.state.set(GameState.GAME_OVER)
            elif death_result is False:
                # PlayerFlow гарантированно создал нового игрока (возврат False)
                new_player = self.player_flow.player
                assert new_player is not None, "респавн не был выполнен"
                # Заменяем МЁРТВОГО игрока (старую ссылку self.player) на нового
                for i, e in enumerate(self.entities):
                    if e is self.player:
                        self.entities[i] = new_player
                        break
                self.player = new_player
                self.camera.update(new_player.rect.x)
            return

        # 3. Ввод через контроллер
        intent = self.controller.handle_input(keys)

        # Вычисляем ширину уровня
        level_width = 0.0
        if self.level is not None and hasattr(self.level, "platforms"):
            if self.level.platforms:
                level_width = max(level_width,
                                  max(p.x + p.width for p in self.level.platforms))
        if (self.level is not None and hasattr(self.level, "flag")
                and getattr(self.level.flag, "rect", None) is not None):
            level_width = max(level_width, self.level.flag.rect.right)

        # ==== core/game.py — в _update ====

        ctx = GameContext(
            platforms=self.level.platforms,
            screen_width=self.config.screen.width,
            player_x=self.player.rect.x if self.player else 0.0,
        )
        # НОВОЕ: задаём ширину уровня как атрибут (без изменения сигнатуры GameContext)
        level_width = 0.0
        if self.level is not None and hasattr(self.level, "platforms"):
            if self.level.platforms:
                level_width = max(level_width, max(p.x + p.width for p in self.level.platforms))
        if (self.level is not None and hasattr(self.level, "flag")
                and getattr(self.level.flag, "rect", None) is not None):
            level_width = max(level_width, self.level.flag.rect.right)
        ctx.level_width = level_width
        # 4. Единый цикл обновления всех сущностей
        for entity in self.entities:
            entity.update(dt, ctx, intent)

        # 5. Логика игры: все коллизии за один проход (делегируем активному режиму)
        self.game_mode.process_collisions(
            self.player,
            self.coins,
            self.coin_collected,
            self.entities,
            self.level.flag_rect,
        )

        # 6. Камера и счётчик
        assert self.player is not None
        # Камере передаём ширину уровня ДО update
        self.camera.set_level_width(level_width)
        self.camera.update(self.player.rect.x)
        self.frame_count += 1

    # --------------------------------------------------------------
    def _draw(self):
        self.renderer.draw(
            RenderState(
                entities=self.entities,
                coins=self.coins,
                coin_collected=self.coin_collected,
                flag_rect=self.level.flag_rect,
                score=self.score_manager.score,
                lives=self.life_manager.lives,
                seconds=self.frame_count,
                state_manager=self.state,
                won=self.won_state,
                game_over=self.game_over,
                fade_level=self.fade_level,
                camera=self.camera,
            )
        )

    # --------------------------------------------------------------
    def _load_level(self, level_name: str):
        """Делегирует загрузку уровня LevelTransition и раскладывает мир по полям.

        Побочный эффект: сбрасывает победные/игровые флаги.
        """
        world = self.level_transition.load_level(level_name)
        self.current_level_name = self.level_transition.current_level_name
        self.level = world["level"]
        self.player = world["player"]
        self.entities = world["entities"]
        self.coins = world["coins"]
        self.coin_collected = world["coin_collected"]

        # Привязка к PlayerFlow
        self.player_flow.bind_level(self.level)
        self.player_flow.bind_player(self.player)

        self.won = False
        self.game_over = False
        self.won_state = False

    def _advance_to_next_level(self) -> bool:
        """Делегирует переход на следующий уровень LevelTransition.

        True — следующий уровень загружен (снова играем); False — следующего
        нет (последний уровень, остаёмся на экране победы).
        """
        world = self.level_transition.advance_to_next_level()
        if world is None:
            return False
        self._apply_world(world)
        self.state.set(GameState.PLAYING)
        return True

    def _apply_world(self, world: dict):
        """Раскладывает мир, возвращённый LevelTransition, по атрибутам Game."""
        self.current_level_name = self.level_transition.current_level_name
        self.level = world["level"]
        self.player = world["player"]
        self.entities = world["entities"]
        self.coins = world["coins"]
        self.coin_collected = world["coin_collected"]
        self.player_flow.bind_level(self.level)
        self.player_flow.bind_player(self.player)
        self.won = False
        self.game_over = False
        self.won_state = False

    def reset_run_state(self):
        """Полный перезапуск игры (кнопка R после победы/поражения)."""
        self.life_manager.reset(self.config.game.lives)
        self.score_manager.reset()
        self.frame_count = 0
        self.fade_level = 0
        self.fade_direction = 0
        self.won = False
        self.game_over = False
        self.won_state = False
        self.state.set(GameState.PLAYING)

        # Рестарт с первого уровня через LevelTransition.
        self._load_level("level_1")

    # --- Прокси на GameOverHandler (состояние фейда/game over живёт в сервисе) ---
    @property
    def game_over(self):
        return self.game_over_handler.game_over

    @game_over.setter
    def game_over(self, value):
        self.game_over_handler.game_over = value

    @property
    def won_state(self) -> bool:
        """Актуальный флаг победы — читаем из активного game_modes."""
        from core.game_mode import ClassicMode
        if isinstance(self.game_mode, ClassicMode):
            return self.game_mode.won
        # другие режимы обязаны выставлять won в процессе process_collisions
        return getattr(self.game_mode, "won", False)

    @won_state.setter
    def won_state(self, value: bool) -> None:
        from core.game_mode import ClassicMode
        if isinstance(self.game_mode, ClassicMode):
            self.game_mode.won = value
        else:
            setattr(self.game_mode, "won", value)

    @property
    def fade_level(self):
        return self.game_over_handler.fade_level

    @fade_level.setter
    def fade_level(self, value):
        self.game_over_handler.fade_level = value

    @property
    def fade_direction(self):
        return self.game_over_handler.fade_direction

    @fade_direction.setter
    def fade_direction(self, value):
        self.game_over_handler.fade_direction = value

    def run(self) -> str:
        """Запускает главный цикл игры.

        Возвращает статус завершения:
          - "quit"  -> приложение закрывается (QUIT)
          - "menu"  -> игрок вышел в меню (ESC / back_to_menu)
        Позволяет GameDispatcher вернуть управление в меню (Фаза A).
        """
        running = True
        while running:
            dt = self.clock.tick(self.config.screen.fps) / 1000.0
            running = self._process_events()
            self._update(dt)
            self._draw()
            pygame.display.flip()
        # Не вызываем pygame.quit() здесь: это делает диспетчер/меню.
        return "menu" if self.back_to_menu else "quit"