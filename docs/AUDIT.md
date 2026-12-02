# AUDIT — JumpGame (архитектурный аудит)

**Дата:** (текущая)
**Версия проекта:** после сбоя, пересобрано, `362 passed`
**Оценка архитектуры:** 8.5 / 10
**Предыдущая оценка:** ~8.5 / 10 (фаза 7) — подтверждена; снижена нагрузка на распухание
**Контекст:** аудит после потери документов при сбое системы; документ составлен заново по фактическому коду.

---

## 1. Резюме

Проект представляет собой **зрелый пиксельный 2D-платформер (pygame)** с хорошо проработанной
архитектурой MVC + строгим соблюдением SOLID/OCP/DIP. Кодовая база чистая: логика
отделена от представления, зависимости инжектируются, точки расширения вынесены в реестры.

Потери после сбоя: утрачены только обзорные документы (AUDIT.md, SESSION_CHECKPOINT.md);
сам код уцелел (working tree clean, 5 незатолканных коммитов). Все 362 теста зелёные.

Архитектура позволяет перейти к следующей цели — **поддержке нескольких платформеров** —
но требует одного структурного дополнения: введения слоя **игрового режима / гейм-диспетчера**
поверх текущего `Game` (см. `ROADMAP_MULTI_GAME.md`).

---

## 2. Скоринг по принципам

| Принцип | Оценка | Комментарий |
|---|---|---|
| **ООП** | 9/10 | Композиция (поведения врагов, состояния игрока), полиморфизм, никаких god-object. |
| **S** (SRP) | 9/10 | Game разгружен; вынесены LevelFlow, LevelTransition, PlayerFlow, GameOverHandler, CollisionDirector. |
| **O** (OCP) | 9/10 | Реестры: ViewFactory, WorldFactory.register(), EnemyBehaviorRegistry, SpriteSource. |
| **L** (LSP) | 8,5/10 | Интерфейсы интерфейс-Protocol (Collidable), базовые классы расширяемы. |
| **I** (ISP) | 8,5/10 | RenderState DTO вместо fat-draw; GameContext — точечный. |
| **D** (DIP) | 9/10 | Composition Root в main.py; Game получает всё через services; отсутствуют глобальные экземпляры. |
| **MVC** | 8,5/10 | Чёткое разделение Model / View / Controller; слабое место — тонкий дубль между Game и сервисами. |

**Средневзвешенная:** 8,5 / 10.

---

## 3. Карта ключевых модулей

### Presentation (View)
- `views/renderer.py` — единственная точка отрисовки кадра; принимает `RenderState`.
- `views/render_state.py` — DTO кадра (ISP).
- `views/view_factory.py` — OCP-реестр «тип → вью».
- `views/sprite_cache.py` — кеш вью анимаций, реестр источников (SpriteSource, OCP).
- `views/character_view.py`, `views/animation.py` — характер-вью и цикл анимации.
- `views/sprites/` — источники кадров (PNG / procedural / pillow).
- `views/tiles/` — генерация платформ + автотайлинг.
- `views/backgrounds/`, `views/hud.py`, `views/coin_icon.py` — фон, HUD, иконки.

### Controller / Input
- `controllers/player_controller.py` — ввод → `PlayerIntent` (без зависимости от pygame-клавиш).

### Model
- `models/base_character.py`, `models/player.py`, `models/player_state.py` (FSM).
- `models/enemy.py`, `models/enemy_behavior.py`, `models/enemy_behaviors_extra.py` (поведения).
- `models/factory.py` (WorldFactory + EnemyBehaviorRegistry), `models/entity.py`, `models/platform.py`.
- `models/collision_system.py` (CollisionSystem — один проход, без мутаций; Protocol Collidable).
- `models/physics.py`, `models/behaviors.py`, `models/model_state.py`.

### Core (Orchestration / Services)
- `core/game.py` — оркестратор главного цикла (DI).
- `core/gameplay.py` — CollisionDirector (игровые правила).
- `core/level_flow.py`, `core/level_transition.py`, `core/player_flow.py`, `core/game_over_handler.py`.
- `core/state_manager.py` (FSM игры), `core/event_bus.py` (шина, Observer + токены).
- `core/context.py` (GameContext), `core/camera.py` (ParallaxCamera), `core/config.py` (Settings).
- `core/geometry.py`, `core/asset_loader.py`, `core/logger.py`.

### Levels / Config / Tools / Audio / Tests
- `levels/` — LevelManager/LevelBuilder, JSON-схема, каталог next_level + мигратор.
- `config/settings.json` — вся конфигурация приложения.
- `audio/` — SoundManager + AudioListener (через EventBus).
- `tools/` — генерация и нарезка спрайтов.
- `tests/` — 362 теста (см. `FILE_TREE.md`).

---

## 4. Соответствие принципам — детально

### ООП ✅
- Композиция: `Enemy` использует поведение (стратегия), `Player` использует FSM (состояние).
- Полиморфизм: рендер через `get_visual_data()` + `CharacterView`; сущности — единый `update(dt,ctx,intent)`.
- Инкапсуляция состояния: `StateManager` / `PlayerStateMachine` / сервисы.

### SRP ✅
- God-объект `Game` разбит на SRP-сервисы. `Game` остаётся тонким оркестратором с прокси-свойствами.

### OCP ✅
- Добавление нового типа врага = регистрация поведения + вью, без правки ядра.
- Новый источник спрайтов = `SpriteCache.register_source()`.
- Новый тип сущности-вью = `ViewFactory.register()`.

### LSP ✅
- `Collidable` Protocol; поведенческие классы взаимозаменяемы в рамках своей иерархии.

### ISP ✅
- `RenderState` вместо fat-draw; `GameContext` отдаёт только нужное; `PlayerIntent` изолирует ввод.

### DIP ✅
- `main.py` — Composition Root; `Game(services=...)`. Никаких глобальных синглтонов для зависимостей.
- Исключение-нюанс: `Settings()` создаётся по умолчанию в `AssetLoader` / `WorldFactory` / `Game`,
  если не передан — приемлемая «default-injection» стратегия.

### MVC ✅
- **Model:** models/, levels/, core/ (логика). **View:** views/. **Controller:** PlayerController.
- Game = координатор между слоями (Controller-роутер), а не «толстый» контроллер.

---

## 5. Отклонения и риски

| # | Отклонение | Серьёзность | Примечание |
|---|---|---|---|
| 1 | Блокировка кадров и дублирование вычисления `level_width` в `Game._update` (считается дважды) | Средняя | Вынести в хелпер/единожды. |
| 2 | Дублирование логики `_load_level` и `_apply_world` (почти одинаковые) | Средняя | Свести к одному приватному методу. |
| 3 | `Game._update` всё ещё плотный (ветки победы/рестарта/смерти) | Средняя | Кандидат на следующий шаг декомпозиции. |
| 4 | Двойной источник правды `current_level_name` (кэш + сервис) | Низкая | Оправдано теневой инициализацией; можно упростить после инициализации services. |
| 5 | `CollisionDirector` хардкодит правила «монета/флаг/враг» именно этого платформера | **Ключевая для multi-game** | Для поддержки нескольких игр нужна параметризация/стратегия (см. ROADMAP). |
| 6 | Игровые правила смешаны в `CollisionDirector` (и физика игрока зашита в `Player.update`) | Средняя | При расширении на Mario потребуется изоляция «правил жанра». |

Подробнее — в `DEVIATIONS.md`.

---

## 6. Статистика

- **Тестов:** 362 (все зелёные через `pytest tests/ -q`).
- **Коммитов впереди origin/main:** 5 (после сбоя не затолканы).
- **Оценка архитектуры:** 8,5/10.
- **Объём:** полноценный playable build с уровнями, врагами, камерой, HUD, аудио, автотайлингом.

---

*См. также: `FILE_TREE.md`, `SOLID_REVIEW.md`, `DEVIATIONS.md`, `ROADMAP_MULTI_GAME.md`.*