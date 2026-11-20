# README — Как подключить World 2-1 к Вашему платформеру

Этот комплект добавляет уровень **World 2-1 (Super Mario Bros)** в проект
«Jump & Reach the Flag» (Python + Pygame, MVC). Код написан в стиле AUDIT.md:
data-driven, модель отделена от отрисовки через DTO, коллизии отдельным классом,
спрайты через реестр.

---

## 1. Что в комплекте
```
world_2_1_data.py   # ДАННЫЕ уровня (тайлы/трубы/монеты/враги/подземелье)
world_2_1.py        # МОДУЛЬ уровня (Level, CollisionSystem, Enemy, Coin,
                    #   SpriteLoader, SPRITE_REGISTRY, демо-цикл)
world_2_1_overview.png  # схема-рендер уровня (визуальная проверка)
LEVEL_PLAN.md       # подробный план встраивания
```

## 2. Установка в структуру проекта
Скопируйте оба `.py` файла в папку `levels/`:
```
levels/
  __init__.py
  world_2_1_data.py
  world_2_1.py
```
Если папка — пакет с относительными импортами, `world_2_1.py` уже содержит
фолбэк `from .world_2_1_data import ...`.

## 3. Подключение нарезанных спрайтов Марио
Укажите пути к Вашим кадрам при создании уровня:
```python
from levels.world_2_1 import Level, SPRITE_REGISTRY

mario_sprites = {
    "run":  ["assets/mario/run_0.png", "assets/mario/run_1.png", "assets/mario/run_2.png"],
    "idle": ["assets/mario/idle_0.png"],
    "jump": ["assets/mario/jump_0.png"],
    "fall": ["assets/mario/fall_0.png"],
    "goomba": ["assets/enemies/goomba_0.png", "assets/enemies/goomba_1.png"],
    # тайлы (необязательно, если рисуете цветами):
    "ground": ["assets/tiles/ground.png"],
    "brick":  ["assets/tiles/brick.png"],
    "q_block":["assets/tiles/question.png"],
    "coin":   ["assets/tiles/coin.png"],
}
level = Level(LEVEL_DATA, sprite_paths=mario_sprites)
```

## 4. Интеграция с Вашим Player / Renderer / Game
Проект уже имеет `PlayerController`, физику Player, `Renderer.view_factory`.
Используйте уровень, НЕ трогая существующую физику игрока:

**В `Game.__init__` (или Composition Root):**
```python
self.current_level = Level(sprite_paths=MARIO_SPRITES)
self.player.rect = pygame.Rect(
    self.current_level.player_spawn["x"]*self.current_level.tile,
    self.current_level.player_spawn["y"]*self.current_level.tile,
    16, 15)
```

**В главном цикле (`Game.run`):**
```python
dt = clock.tick(60)/1000.0
intent = player_controller.read()                      # существует
player.update(dt, intent)                              # физика Player (ваша)
player.rect.x += player.vx; blocked = level.collisions.resolve(player.rect, player.vx, 0)
player.rect.y += player.vy; blocked = level.collisions.resolve(player.rect, 0, player.vy)
if "down" in blocked: player.on_ground = True
level.update(dt, camera_x)                             # враги/монеты
coin_gain = level.collect_coin(player.rect)            # сбор монет
if coin_gain:
    event_bus.emit(GameEvents.COIN, amount=coin_gain)  # Ваш EventBus (Observer)
# камера
camera_x = max(0, min(player.rect.x - 200, level.world_width_px() - WINDOW_W))
```

**Отрисовка через Ваш Renderer (передаём DTO):**
```python
tiles, pipes, coins, enemies, goal = level.get_visible(camera_x, WINDOW_W)
renderer.draw_tiles(screen, tiles, camera_x, SPRITE_REGISTRY)
renderer.draw_pipes(screen, pipes, camera_x)
renderer.draw_coins(screen, coins, camera_x)
for e in enemies:
    view = view_factory.view_for(e)                    # Ваш ViewFactory (OCP)
    view.render(screen, e.get_visual_data(), camera_x)
renderer.draw_player(screen, player.get_visual_data(), camera_x, SPRITE_REGISTRY)
```

## 5. Подземная секция
При входе игрока в трубу-вход (`level.pipes[0]`) переключите сцену:
```python
und = level.underground          # {"x0","x1","y0","y1","brick_color","coins"}
renderer.draw_underground(screen, und, camera_x)   # чёрный фон + бирюз. кирпичи
for c in und["coins"]:
    renderer.draw_coin_at(screen, (c["x"]+und["x0"])*16, (c["y"]+und["y0"])*16, camera_x)
```

## 6. Регистрация Гумбы через EnemyBehaviorRegistry (OCP)
```python
from models.enemy_behaviors_extra import ...   # пример из AUDIT Фаза 12
from models.enemy_behaviors import EnemyBehaviorRegistry
EnemyBehaviorRegistry.register("goomba", GoombaBehavior)  # ход + squash
```

## 7. Автономный запуск демо
```bash
python -m levels.world_2_1
# или
python levels/world_2_1.py
```
Откроется окно: стрелки = движение, пробел = прыжок, красный — старт, зелёный — финиш.

---

## 8. Тесты
Автономный модуль самопроверяем: `Level()`, `CollisionSystem`,
`collect_coin`, `get_visible` проверены (см. сообщение агента). В проекте
добавьте тест по образцу:
```python
def test_world2_1_ground_collision():
    from levels.world_2_1 import Level
    lv = Level()
    rect = pygame.Rect(2*16, 12*16, 16, 15)
    assert lv.collisions.is_on_ground(rect)
```
