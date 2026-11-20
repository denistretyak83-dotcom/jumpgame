# World 2-1 (Super Mario Bros) — интеграция в платформер "jumpgame"

Уровень воссоздан по визуальной схеме (НЕ извлечён из ROM) и оформлен как
**файл данных** в формате вашего MVC/DIP проекта, а не как автономный демо.

## Куда положить
Скопируйте:

```
levels/world_2_1.json            ->  <корень>-проекта/levels/world_2_1.json
tools/build_world_2_1.py         ->  <корень>-проекта/tools/build_world_2_1.py
```

Ваш `LevelManager` уже читает `levels/<name>.json`, поэтому файл в этой папке
подхватится автоматически — ничего менять в ядре не нужно.

## Как подключить в цепочку уровней (next_level)
`LevelManager` и `Game._load_level` оперируют именем уровня. Уровень
`world_2_1.json` содержит `"next_level": null` (это последний в цепочке),
а `player_spawn` стоит у стартового замка.

Вариант A — добавить как последний уровень (рекомендуется):
в `level_2.json` выставьте
```json
"next_level": "world_2_1"
```
Тогда `Game` при завершении `level_2` автоматически загрузит `world_2_1`.

Вариант B — сделать предпоследним (если позже добавите world_2_2):
в `world_2_1.json` установите
```json
"next_level": "world_2_2"
```
и создайте `levels/world_2_2.json`.

Вариант C — напрямую, без next_level:
в любом месте (хук/отладка/меню):
```python
game.level_transition.load_level("world_2_1")   # обёртка над level_manager.load_level
# либо
game._load_level("world_2_1")
```
`Game._load_level` / `_apply_world` распакуют world->{"level","player","entities",
"coins","coin_collected",...} и переподвяжут `player_flow.bind_level(...)`.

## Style, которые понимает движок (для 2-1)
Файл использует только строковые `style` из схемы `validate_platform`. Для
отрисовки вам нужны готовые тайлсеты/спрайты под эти ключи в `SpriteCache` /
`Renderer`:

| style             | что это                                | отрисовка            |
|-------------------|----------------------------------------|----------------------|
| `grass_top`       | земля с травой сверху (сплошная полоса)| спрайт земли+grasstop|
| `brick`           | обычный кирпич (32x32)                 | тайл кирпича         |
| `question`        | ?-блок (призрачный блок)               | анимир./обычный блок |
| `pipe_top`        | зелёная труба — верх 32x32             | тайл "шапки" трубы   |
| `pipe_body`       | зелёная труба — ножка 24px             | тайл "тела" трубы    |
| `castle_brick`    | стартовый/финальный замок              | кирпич замка (серый) |
| `underground_brick`| кирпич подземной секции (бирюзовый)   | тайл подземного кирпича |
| `coin`            | монета (RectPosition 16x16)            | спрайт монеты        |

> Кирпичные ряды и ?-блоки размещаются отдельными `Platform` 32x32.
> Трубы представлены парой блоков (`pipe_top`+`pipe_body`) — так они
> проходят `validate_platform` (нужны x,y,w,h,style).

## Как устроена подземная секция
Схема `level_schema.validate_level` не знает про отдельное поле `underground`.
Поэтому секция представлена **двумя способами одновременно** (задокументировано):

1. **В основном наборе `platforms`/`coins`** — кирпичи подземки добавлены как
   `Platform` со стилем `"underground_brick"`, монеты — как обычные `coins`.
   Так секция рендерится/сталкивается стандартным пайплайном и проходит
   `validate_level` без изменений.
2. **Доп. поле `"underground"`** (необязательно, движок игнорирует, если не знает):
   ```json
   "underground": {
     "enabled": true,
     "label": "underground_section",
     "style_theme": "underground_brick",
     "platforms": [ {стандартные Platform ...} ],
     "coins":     [ {стандартные coin ...} ]
   }
   ```
   Если хотите перекрасить фон подземки в чёрный и тёмные блоки — движок может
   читать `raw["underground"]["style_theme"]` в `LevelManager.load_level` и
   передавать тему в `RenderState` для смены фона/палитры. Это расширение, которое
   **не ломает** текущую `validate_level` (поле `underground` просто игнорируется
   валидатором).

## Проверка качества (валидация + сборка)
```bash
python tools/build_world_2_1.py            # найдёт levels/world_2_1.json сам
python tools/build_world_2_1.py levels/world_2_1.json
```
Скрипт (аналог `validate_level` + `LevelBuilder`/`LevelManager`):
1. проверяет обязательные ключи уровня и врагов, поведение;
2. строит `LevelData` через фабрики `platform/flag/coin/enemy`;
3. проверяет совместимость с `CollisionDirector`
   (`level.flag_rect`, список `coins`, список `enemies`, `Platform.rect/.style`);
4. выводит резюме подземной секции.

Прогон показал:
```
[1] validate_level: OK
[2] platforms=80 coins=35 enemies=6, player_spawn=(50,458), next_level=None
[3] flag_rect=(10560,298); coins ok; enemies=6 (walker); styles=[brick, castle_brick,
    grass_top, pipe_body, pipe_top, question, underground_brick]
[4] underground: enabled, theme=underground_brick, platforms=19, coins=8
```

## Что осталось дорисовать (визуальная красота)
- **Тайлсет труб** (`pipe_top`/`pipe_body`): зелёные градиенты, тёмная окантовка.
- **Тайлсет кирпичей** (`brick`/`castle_brick`/`underground_brick`): классический
  SMB-кирпич, серый замковый, бирюзовый подземный.
- **Спрайт земли `grass_top`**: ряд травяных "зубчиков" по верхней кромке.
- **?-блок**: анимация/MIDI-подсветка; стандартный жёлтый блок с "?".
- **Монета**: блеск-анимация (2 кадра).
- **Фон**: холмы/облака на поверхности, чёрный+кирпич в подземке
  (через `underground.style_theme`).
- **Спрайт флага** на флагштоке `flag` (цель уровня).

## Ограничения/решения
- Координаты разумные для экрана ~800px; полоса земли идёт по всей длине 11200px.
- 6 Гумба — поведение `walker` (ходьба между left/right), sprite `goomba`.
- Соблюдён каталог уровней: имя файла = имя уровня = `"world_2_1"`.
