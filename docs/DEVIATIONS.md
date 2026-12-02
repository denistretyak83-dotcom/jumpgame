# DEVIATIONS — JumpGame (отклонения и план доработки)

> Конкретные места в коде, где архитектура отклоняется от эталона,
> с готовыми предложениями по устранению. Сгруппировано по приоритету.

---

## Приоритет 1 (рекомендуется сделать до multi-game)

### D1. Хардкод игровых правил «монета/флаг/враг» в CollisionDirector

**Файл:** `core/gameplay.py` — `CollisionDirector.process(...)`
**Проблема:** директор жёстко зашивает правила именно этого платформера
(монета=+очко, враг=смерть, флаг=победа). Для поддержки другого платформера
(Mario) эти правила не подходят.

**Рекомендация:** ввести **интерфейс игрового режима** (`GameMode` / стратегию), который
реализует `process()` по-своему. Текущий логика вынести в `ClassicMode`. `CollisionDirector`
станет тонким диспетчером на выбранный режим.

```python
class GameMode(Protocol):
    def process(self, player, coins, coin_collected, entities, flag_rect, event_bus): ...

class ClassicMode(GameMode):   # текущая логика
    ...
class MarioMode(GameMode):     # будущий клон Mario
    ...
```
Выбор режима — через `services["game_mode"]` (DIP), Composition Root собирает нужный.

---

### D2. «Толстый» `Game._update` — точка роста при добавлении типов игр

**Файл:** `core/game.py` — `_update()`
**Проблема:** метод совмещает: конец уровня → переход, game-over/рестарт, смерть/респавн,
ввод, единый цикл сущностей, коллизии, камеру.

**Рекомендация:** вынести «конец уровня» (победа/переход/рестарт) в `LevelFlow`,
а «смерть/респавн» — в `PlayerFlow` (уже частично есть). `Game._update` должен стать
коротким конвейером:

```python
def _update(self, dt):
    if self.state.has_ended():
        self._handle_ended(dt)      # VictoryFlow / GameOverHandler
        return
    self._process_input_and_entities(dt)   # через сущности + GameMode
```

---

## Приоритет 2 (гигиена кода, низкий риск)

### D3. Дублирование вычисления `level_width` в `_update`

**Файл:** `core/game.py`
**Проблема:** блок вычисления ширины уровня считается **дважды** подряд.

**Рекомендация:** вычислить один раз в начале `_update` и переиспользовать:

```python
def _compute_level_width(self) -> float:
    w = 0.0
    if self.level is not None and getattr(self.level, "platforms", None):
        w = max(w, *(p.x + p.width for p in self.level.platforms))
    if self.level is not None and getattr(self.level.flag, "rect", None):
        w = max(w, self.level.flag.rect.right)
    return w
```

---

### D4. Дублирование `_load_level` и `_apply_world`

**Файл:** `core/game.py`
**Проблема:** оба метода почти одинаково раскладывают мир по полям.

**Рекомендация:** оставить один приватный метод `_apply_world(world, level_name=None)`,
а `_load_level` сделать тонкой обёрткой над ним.

---

### D5. Двойной источник правды `current_level_name`

**Файл:** `core/game.py`
**Проблема:** значение живёт и в кэш-атрибуте `_level_transition_cache`, и в
`level_transition.current_level_name`.

**Рекомендация:** после инициализации services убрать кэш-путь и всегда читать
из `level_transition`. Приёмлемо только при ранней инициализации до создания сервиса.

---

## Приоритет 3 (на будущее, не блокирует)

### D6. Физика игрока «зашита» в `Player.update`

**Файл:** `models/player.py`
**Проблема:** границы мира, гравитация через `_cfg.physics`, jump_strength — жёстко внутри
класса. Для разных игр может понадобиться разная физика.

**Рекомендация:** вынести параметры физики/границ в отдельный `PlayerPhysics`-компонент
(стратегия), инжектируемый в `Player`. Пригодится для Mario (другая гравитация/управление).

---

### D7. `Enemy.get_visual_data` жёсткий `anim_hint="walk"`

**Файл:** `models/enemy.py`
**Рекомендация:** выводить `anim_hint` из текущего поведения (`behavior.anim_key()`),
чтобы новые поведения могли иметь свои анимации.

---

## Сводная таблица

| # | Место | Тип | Приоритет | Эффект |
|---|---|---|---|---|
| D1 | `core/gameplay.py` | Архитектурный (multi-game) | 1 | Разблокирует поддержку нескольких игр |
| D2 | `core/game.py` | Архитектурный | 1 | Упрощает добавление типов игр |
| D3 | `core/game.py` | Гигиена | 2 | Убирает дубль |
| D4 | `core/game.py` | Гигиена | 2 | Убирает дубль |
| D5 | `core/game.py` | Гигиена | 2 | Единый источник |
| D6 | `models/player.py` | Расширение | 3 | Другой жанр физики |
| D7 | `models/enemy.py` | Расширение | 3 | Новые анимации |