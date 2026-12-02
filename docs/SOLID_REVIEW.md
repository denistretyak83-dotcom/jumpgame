# SOLID_REVIEW — JumpGame (пофайловый разбор принципов)

> Детальный разбор реализации каждого принципа с указанием конкретных файлов
> и мест в коде. Оценка по шкале 1–10.

---

## S — Single Responsibility Principle (SRP)

**Оценка: 9/10**

Центральный бой — `Game` — декомпозирован на SRP-сервисы. Ни один класс не несёт
более одной ответственности:

| Класс | Файл | Ответственность |
|---|---|---|
| `PlayerFlow` | `core/player_flow.py` | смерть / респавн / жизни игрока |
| `LevelFlow` | `core/level_flow.py` | загрузка уровня и сборка мира |
| `LevelTransition` | `core/level_transition.py` | каталог уровней + переходы по next_level |
| `GameOverHandler` | `core/game_over_handler.py` | фейд game-over + рестарт по R |
| `CollisionDirector` | `core/gameplay.py` | коллизии → игровые правила |
| `CollisionSystem` | `models/collision_system.py` | чистый подсчёт коллизий (без правил) |
| `LevelManager/Builder` | `levels/level_manager.py` | загрузка JSON / сборка LevelData |
| `ViewFactory` | `views/view_factory.py` | реестр модель → вью |
| `SpriteCache` | `views/sprite_cache.py` | кеш вью + выбор источника кадров |

**Нарушение/риск:** `Game._update` всё ещё плотный (ветки победы / game-over / рестарта /
смерти / респавна). Это не «god-object», но самый насыщенный метод оркестратора.

---

## O — Open/Closed Principle (OCP)

**Оценка: 9/10**

Расширение без модификации существующего кода достигается через реестры:

| Реестр | Файл | Что добавляется без правки ядра |
|---|---|---|
| `WorldFactory.register()` | `models/factory.py` | новый тип объекта уровня |
| `EnemyBehaviorRegistry` | `models/enemy_behavior.py` | новое поведение врага |
| `ViewFactory.register()` | `views/view_factory.py` | вью для нового типа сущности |
| `SpriteCache.register_source()` | `views/sprite_cache.py` | новый источник кадров |
| `PlayerStateMachine` | `models/player_state.py` | новое состояние игрока (FSM) |

Пример: добавить врага-«stomper» для Mario = новый класс поведения + регистрация
в `EnemyBehaviorRegistry`, **не трогая** `Enemy`, `Game`, `CollisionDirector`.

---

## L — Liskov Substitution Principle (LSP)

**Оценка: 8,5/10**

- `BaseCharacter` — базовый тип для `Player` и `Enemy`; оба подставляются в
  `update(dt, ctx, intent)` и `get_visual_data()`. ✅
- `EnemyBehavior` (ABC) — `Walker/Chaser/Flyer/Jumper` взаимозаменяемы в `Enemy`. ✅
- `PlayerState` (ABC) — состояния подставляемы в FSM. ✅
- `Collidable` (Protocol) в `collision_system.py` — сущность достаточно иметь `.rect`. ✅

Минорный риск: `Enemy.get_visual_data()` жёстко задаёт `anim_hint="walk"`, что
может ломать вью для не-walk поведения — но флаер всё же использует "walk"-кадры
как базовые (визуально приемлемо).

---

## I — Interface Segregation Principle (ISP)

**Оценка: 8,5/10**

- `RenderState` (DTO) заменил fat-draw `Renderer.draw(~12 аргументов)`. ✅
- `GameContext` отдаёт только минимум (`platforms/screen_width/player_x/level_width`). ✅
- `PlayerIntent` изолирует ввод (left/right/jump_pressed) от клавиатуры. ✅
- `CollisionResult` — структурированный результат без лишнего API. ✅

---

## D — Dependency Inversion Principle (DIP)

**Оценка: 9/10**

- `main.py` — **Composition Root**: единственное место создания зависимостей.
- `Game(services={...})` — всё инфраструктурное инжектится; Game не создаёт
  зависимости (только дефолты при отсутствии сервисов — приемлемая стратегия).
- `AssetLoader`, `WorldFactory`, `SpriteCache` принимают `config` через DI.
- Слой View зависит от абстракций (`SpriteSource`, `CharacterView`), а не от реализации.

**Нюанс:** `Settings()` создаётся по умолчанию в нескольких конструкторах, если
не передан. Это «default-injection», не нарушает DIP, но желательно держать
единый источник в Composition Root.

---

## MVC — Model-View-Controller

**Оценка: 8,5/10**

- **Model:** `models/`, `levels/`, `core/` (логика, состояния, коллизии).
- **View:** `views/` (рендер, спрайты, анимации, HUD).
- **Controller:** `controllers/player_controller.py` (ввод).
- **Координатор:** `Game` связывает слои через DI и делегирует сервисам.

Положительно: View никогда не трогает состояние Model напрямую — всё через
`get_visual_data()` и `RenderState`. Ввод изолирован от View.

---

## Общая оценка

| Принцип | Оценка |
|---|---|
| SRP | 9.0 |
| OCP | 9.0 |
| LSP | 8.5 |
| ISP | 8.5 |
| DIP | 9.0 |
| MVC | 8.5 |
| **Средне** | **8,75 / 10** |