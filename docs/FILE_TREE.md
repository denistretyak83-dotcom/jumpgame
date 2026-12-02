# FILE_TREE — JumpGame (иерархическая структура проекта)

> Полная структура всех файлов с кратким описанием модуля.

```
JumpGame/
│
├── main.py
│   └── Composition Root (DIP): настраивает Settings → GameLogger → build_services() → Game.
│       Единственное место создания внешних зависимостей инфраструктуры.
│
├── config/
│   └── settings.json
│       └── Вся конфигурация: screen, colors, player, physics, enemy, game,
│           animation, collision, assets, logging. Читается Settings() в config.py.
│
├── audio/
│   ├── __init__.py
│   ├── sound_manager.py      ── SoundManager: загрузка/воспроизведение звуков и музыки.
│   └── audio_listener.py     ── attach_audio_listener(bus, sounds): подписка на события → звук.
│
├── controllers/
│   ├── __init__.py
│   └── player_controller.py  ── PlayerController: клавиатура → PlayerIntent (без pygame.K_*).
│
├── core/                     ── Оркестрация, сервисы, системный слой
│   ├── __init__.py
│   ├── asset_loader.py       ── AssetLoader: загрузка/кеш шрифтов и кадров спрайтов.
│   ├── camera.py             ── ParallaxCamera: скроллинг за игроком + параллакс фона + clamp.
│   ├── config.py             ── Settings + dataclass'ы секций (Screen/Physics/Player/...).
│   ├── context.py            ── GameContext: контекст кадра для update(dt,ctx,intent).
│   ├── event_bus.py          ── EventBus (Observer, токенизированная подписка) + GameEvents.
│   ├── game.py               ── Game: оркестратор главного цикла, DI, прокси на сервисы.
│   ├── game_over_handler.py  ── GameOverHandler (SRP): фейд game-over + рестарт по R.
│   ├── game_services.py      ── LifeManager, RespawnService, ScoreManager.
│   ├── gameplay.py           ── CollisionDirector: коллизии → игровые правила (счёт/смерть/флаг).
│   ├── geometry.py           ── RectPosition и геометрические утилиты.
│   ├── level_flow.py         ── LevelFlow (SRP): загрузка уровня и сборка мира.
│   ├── level_transition.py   ── LevelTransition (SRP): каталог уровней + переходы по next_level.
│   ├── logger.py             ── GameLogger: ротация логов.
│   ├── player_flow.py        ── PlayerFlow (SRP): смерть/респавн/жизни игрока.
│   └── state_manager.py      ── StateManager + GameState (PLAYING / WON / GAME_OVER).
│
├── levels/                   ── Загрузка и схема уровней
│   ├── __init__.py
│   ├── level_manager.py      ── LevelManager/LevelBuilder: JSON → LevelData, кеш, next_level.
│   ├── level_schema.py       ── JSON-схема уровней (валидация / I1).
│   ├── build_world_2_1.py    ── Генератор/сборка мира (версия 2.1).
│   ├── world_2_1.py          ──  Мир 2.1 (компоненты).
│   ├── world_2_1_data.py     ── Данные уровня 2.1.
│   └── level_1.json          ── Пример уровня в JSON (фактически levels/).
│
├── models/                   ── Доменная модель (Model в MVC)
│   ├── __init__.py
│   ├── base_character.py     ── BaseCharacter: общая база игрока и врагов.
│   ├── behaviors.py          ── FallDeathBehavior, CallableRespawnBehavior и др.
│   ├── collision_system.py   ── CollisionSystem (R6): один проход коллизий, Collidable Protocol.
│   ├── enemy.py              ── Enemy: враг; поведение через EnemyBehavior (композиция).
│   ├── enemy_behavior.py     ── Walker/Chaser/Flyer/Jumper + EnemyBehaviorRegistry (OCP).
│   ├── enemy_behaviors_extra.py — Дополнительные поведения/вариации.
│   ├── entity.py             ── Базовый Entity.
│   ├── factory.py            ── WorldFactory (registry pattern, OCP) + EnemyBehaviorRegistry.
│   ├── model_state.py        ── ModelVisualData: логическое состояние для вью.
│   ├── physics.py            ── Применение физики (гравитация/прыжок).
│   ├── platform.py           ── Platform (tile_style).
│   ├── playable_character.py ──  Интерактивный персонаж (тонкая прослойка игрока).
│   ├── player.py             ── Player: игрок, текущая FSM, ведение движения/границ.
│   └── player_state.py       ── PlayerStateMachine + состояния (Idle/Run/Jump/Fall) (FSM).
│
├── views/                    ── Представление (View в MVC)
│   ├── __init__.py
│   ├── animation.py          ── Animation: цикл кадров по таймингу.
│   ├── character_view.py     ── CharacterView: логика → кадр (build_state/render).
│   ├── coin_icon.py          ── make_coin_icon: пиксельная иконка монеты.
│   ├── hud.py                ── draw_retro_hud, draw_pixelated_fade.
│   ├── render_state.py       ── RenderState: DTO кадра (ISP).
│   ├── renderer.py           ── Renderer: единая отрисовка кадра, реестр вью (OCP).
│   ├── sprite_cache.py       ── SpriteCache: кеш CharacterView + реестр SpriteSource.
│   ├── view_factory.py       ── ViewFactory: OCP-реестр «тип модели → вью».
│   │
│   ├── backgrounds/
│   │   ├── __init__.py
│   │   ├── background.py     ── Базовый фон.
│   │   └── retro.py          ── RetroBackground: ретро-фон (параллакс).
│   │
│   ├── sprites/
│   │   ├── __init__.py
│   │   ├── sprite_source.py    ── SpriteSource (Protocol) + PngSpriteSource.
│   │   ├── pillow_source.py    ── PillowSpriteSource (ретро-арт через Pillow, ФР-6).
│   │   ├── procedural.py       ── ProceduralSpriteSource (генератор спрайтов 90-х).
│   │   └── pillow_palette.py   ── Палитры для Pillow-источника.
│   │
│   ├── tiles/
│   │   ├── __init__.py
│   │   ├── autotile.py       ── AutoTiler + TILE_MASK_* для автотайлинга.
│   │   ├── retro.py          ── RetroTiles: генерация плиток (grass/floating/brick).
│   │   └── tiles.py          ── TileFactory: типизированные плитки.
│
├── tests/                    ── 362 теста (pytest)
│   ├── __init__.py
│   ├── conftest.py           ── Общие фикстуры.
│   ├── test_autotile.py      ── Автотайлинг плиток.
│   ├── test_base_character.py
│   ├── test_behaviors.py     ── Поведения (FallDeath/CallableRespawn).
│   ├── test_camera.py        ── ParallaxCamera (скроллинг + clamp).
│   ├── test_collision_system.py
│   ├── test_context.py       ── GameContext.
│   ├── test_enemy.py
│   ├── test_enemy_behavior.py
│   ├── test_enemy_behavior_extra.py
│   ├── test_entity.py
│   ├── test_event_bus.py     ── EventBus + токены.
│   ├── test_factory.py       ── WorldFactory.
│   ├── test_game_dip.py      ── DI через services.
│   ├── test_game_flow.py     ── Главный цикл Game.
│   ├── test_game_over_handler.py
│   ├── test_game_services.py ── LifeManager/ScoreManager/RespawnService.
│   ├── test_geometry.py
│   ├── test_level_flow.py
│   ├── test_level_manager.py
│   ├── test_level_schema.py
│   ├── test_level_transition.py
│   ├── test_logger.py
│   ├── test_parallax.py
│   ├── test_physics.py
│   ├── test_pillow_source.py
│   ├── test_platform.py
│   ├── test_playble_character.py
│   ├── test_player.py
│   ├── test_player_controller.py
│   ├── test_player_flow.py
│   ├── test_player_state_machine.py
│   ├── test_procedural_sprite.py
│   ├── test_renderer.py      ── Renderer.draw(RenderState) — исправлен (камера .x).
│   ├── test_settings.py
│   ├── test_sprite_source.py
│   ├── test_squash_stretch.py
│   ├── test_state_manager.py
│   ├── test_theme.py         ── Тема/цвета монет (COIN_*).
│   ├── test_tile_edges.py
│   └── test_view_factory.py  ── ViewFactory/реестр.
│
├── tools/                    ── Инструменты (разработка)
│   ├── generate_256.py       ── Генерация спрайтов (палитра 256).
│   ├── generate_sprites.py   ── Генерация спрайтов.
│   ├── slice_sprite_sheet.py ── Нарезка атласа.
│   └── sprite_sheet_slicer.py
│
├── docs/                     ── Документация (этот пакет)
│   ├── AUDIT.md              ── ← текущий аудит
│   ├── FILE_TREE.md          ── ← эта структура
│   ├── SOLID_REVIEW.md
│   ├── DEVIATIONS.md
│   └── ROADMAP_MULTI_GAME.md
│
├── .github/workflows/
│   ├── ci.yml                ── CI (запуск тестов).
│   └── release.yml           ── Сборка релиза.
│
└── assets/                   ── Ресурсы (спрайты/звуки/шрифты)
    ├── fonts/                ── PressStart2P-Regular.ttf и др.
    ├── sprites/              ── PNG-кадры (player_*, enemy_*, ...).
    └── sounds/               ── bgm_song.ogg и эффекты.
```