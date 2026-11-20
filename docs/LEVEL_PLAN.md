# План встраивания уровня World 2-1 (Super Mario Bros) в Pygame-платформер

> Цель: встроить наземную часть + подземную секцию уровня World 2-1,
> используя уже нарезанные спрайты персонажей Марио. Уровень воссоздан
> **по визуальной схеме** (скриншот `NES_..._World_2-1.png`), а не из ROM.

---

## 1. Резюме текущего проекта (по AUDIT.md)

Проект — платформер **«Jump & Reach the Flag»**, Python + Pygame, **MVC-архитектура**.

**Пакеты / слои (чистая структура):**
- `core/` — геометрия (`geometry.RectPosition`, замена `pygame.Rect` в моделях),
  физика, коллизии;
- `models/` — `Player`, `Enemy`, `PlayerStateMachine`, `EnemyBehaviorRegistry`,
  `PlayableCharacter` Protocol;
- `views/` — `Renderer`, `ViewFactory` (OCP-реестр вью Player/Enemy), `coin_icon`;
- `controllers/` — `PlayerController` (единственный читатель ввода → `PlayerIntent`);
- `levels/` — JSON → `LevelBuilder` → фабрики (data-driven);
- `audio/`, `main.py` (тонкая точка входа).

**Что уже реализовано и работает:**
- Главный цикл, обработка событий, физика игрока, `CollisionSystem`,
  `CollisionDirector` (игровые правила), `PlayerFlow` (смерть/респавн),
  `LevelTransition`, `GameOverHandler`, EventBus (Observer), state machine игрока,
  data-driven загрузка уровней из JSON.

**Ключевые контракты (что нужно соблюдать при встраивании):**
- Модель не знает про Pygame-отрисовку: данные наружу идут через
  `get_visual_data()` / `get_tiles_dto()` → DTO (аналог `ModelVisualData`).
- Коллизии вынесены в отдельный компонент (`CollisionDirector` / `CollisionSystem`).
- Вью подключаются через реестр (`ViewFactory`, `register_view`),
  враги — через `EnemyBehaviorRegistry` (OCP: новый враг = одна регистрация).

**Что ещё предстоит (из замечаний AUDIT.md):**
- `Animatable` Protocol объявлен, но не используется.
- Физика «заземлённых» врагов (walker/chaser/zigzag) — будущая задача.
- Строгая типизация `views/` и `audio/` отложена.

---

## 2. Результат анализа скриншота World 2-1

Скриншот — составное изображение (стадий-овервью). По цветовому профилю извлечены
координаты структур (тайлы по 16 px). Обнаружено:

**Наземная часть (основная):**
- **Земля/пол:** сплошная кирпичная лента во всю ширину (~200+ тайлов),
  поверхность на фиксированной высоте.
- **Трубы (5 шт.)** зелёные `rgb(0,168,0)` на тайл-колонках ≈ 44, 74, 100, 122, 160;
  разной высоты (выше/ниже) — используются как паркур-препятствия.
- **Кирпичные платформы и «?»-блоки** на высоте ~4 тайла над полом на участках
  (примерно в районе x≈16-24, 35-41, 53-70, 81-96, 103-106, 200-206).
- **Холмы** на заднем плане (декорация, без коллизий).
- **Финальная зона** — флагшток + замок в правой части.

**Подземная секция:**
- Чёрный фон, **бирюзовые кирпичи**, ряды **монет** (по 3-5 в арке/линии).
- Паттерны монет: `{4,2},{6,2},{8,2}`, `{12,4},{14,4},{16,4}`, `{20,2},{22,2}`,
  `{30,3},{33,3},{36,3}` и т.п.

> Точные координаты скриншота — индикативные; в коде расстановка дана
> в удобных круглых тайл-координатах, чтобы её легко было править.

---

## 3. Архитектура встраиваемого уровня

Созданы два файла, согласованных со стилем проекта:

```
lyve/  (вставить в levels/)
  world_2_1_data.py   # DATA-ДАННЫЕ уровня (list/dict тайлов, объекта)
  world_2_1.py        # МОДЕЛЬ + коллизии + реестр спрайтов + демо-запуск
```

### 3.1 Представление тайлов/объектов (data-driven)
Уровень — **декларативный словарь** `LEVEL_DATA`:
```json
{
  "tiles":   [ {"tile":"ground","x":0,"y":13}, {"tile":"?","x":21,"y":9}, ... ],
  "pipes":   [ {"x":44,"y":11}, ... ],
  "coins":   [ {"x":82,"y":6}, ... ],
  "enemies": [ {"type":"goomba","x":28}, ... ],
  "underground": {"x0":0,"x1":46,"y0":15,"y1":23,
                   "brick_color":(0,148,148), "coins":[...]},
  "player_spawn": {"x":2,"y":12},
  "goal": {"x":212,"y":12},
  "hills": [...]
}
```
"?"-блоки помечаются отдельным типом, чтобы вью мог рисовать разный контент.

### 3.2 Классы и функции в `world_2_1.py`
| Класс / функция | Роль |
|---|---|
| `Level.__init__(data, sprite_paths)` | строит тайлы, коллизии, объекты, грузит спрайты |
| `Level.get_tiles_dto()` | DTO для View (без pygame в модели) — как `get_visual_data()` |
| `Level.get_visible(camera_x, view_w)` | кадрирование по камере |
| `Level.collect_coin(rect)`, `Level.update(dt, camera)` | игровая логика |
| `CollisionSystem` | коллизии Rect↔тайлы (`collide_rect`, `is_on_ground`, `resolve`) |
| `Enemy`, `Coin` | враг-Гумба и монета с `get_visual_data()` |
| `SpriteLoader`, `SPRITE_REGISTRY` | загрузка нарезанных спрайтов Марио |
| `DemoPlayer` | пример-мост (в проекте замените на Вашего `Player`) |

### 3.3 Подключение нарезанных спрайтов Марио
Нарезанные кадры регистрируются в `SPRITE_REGISTRY` и загружаются классом
`SpriteLoader`:
```python
from world_2_1 import Level, SPRITE_REGISTRY
Level(sprite_paths={
    "run":  ["sprites/mario_run_0.png","sprites/mario_run_1.png","sprites/mario_run_2.png"],
    "idle": ["sprites/mario_idle_0.png"],
    "jump": ["sprites/mario_jump_0.png"],
    "fall": ["sprites/mario_fall_0.png"],
})
```
Ваш `PlayerView`/`Renderer` читает состояние игрока (idle/run/jump/fall)
и берёт соответствующий кадр из `SPRITE_REGISTRY`.

---

## 4. Пример построения уровня и главного цикла интеграции

```python
import pygame
from world_2_1 import Level, SPRITE_REGISTRY

level = Level(sprite_paths=OUR_SPRITES)      # построение из данных

# --- главный цикл (уже есть в проекте) ---
running = True
camera_x = 0
while running:
    dt = clock.tick(60)/1000.0
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
    intent = player_controller.read()         # Ваш PlayerController
    player.update(dt, intent)                  # Ваша физика Player
    level.update(dt, camera_x)                 # враги/монеты
    level.collect_coin(player.rect)            # сбор монет
    camera_x = clamp(player.rect.x - 200, 0, level.world_width_px()-WIN_W)

    # --- отрисовка через Ваш Renderer/ViewFactory ---
    tiles, pipes, coins, enemies, goal = level.get_visible(camera_x, WIN_W)
    renderer.draw_background(screen, camera_x) # небо/холмы
    renderer.draw_tiles(screen, tiles, camera_x, SPRITE_REGISTRY)
    renderer.draw_pipes(screen, pipes, camera_x)
    renderer.draw_coins(screen, coins, camera_x)
    renderer.draw_enemies(screen, enemies, camera_x, view_factory)
    renderer.draw_player(screen, player.get_visual_data(), camera_x, SPRITE_REGISTRY)
    renderer.draw_goal(screen, goal, camera_x)
```

---

## 5. Что предстоит сделать в проекте пользователя отдельно
- **Переход в подземелье:** при войти в трубу-вход (`pipes[0]`) — заменить фон
  на чёрный, включить отрисовку бирюзовых кирпичей и `UNDERGROUND["coins"]`
  (можно переиспользовать `Level` с `underground`-флагом или вторую сцену).
- **Регистрация вью врагов:** Гумба через `EnemyBehaviorRegistry`
  (OCP, как в AUDIT Фаза 12).
- **`PlayableCharacter`/`Animatable`:** Ваш `Player` уже реализует `PlayableCharacter`;
  для спрайтов можно задействовать протокол `Animatable`.

---

## 6. Файлы результата
- `world_2_1_data.py` — данные уровня (тайлы/трубы/монеты/враги/подземелье).
- `world_2_1.py` — модуль уровня (модель+коллизии+спрайты+демо).
- `world_2_1_overview.png` — схема-рендер уровня (для визуальной проверки).
- `README_embed.md` — инструкция подключения к проекту.
