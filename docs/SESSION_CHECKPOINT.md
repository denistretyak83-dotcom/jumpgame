# SESSION_CHECKPOINT — JumpGame (передача сессии)

> **Читать первым перед началом новой сессии.**
> Статус: проект восстановлен после потери документов при сбое; документы и
> рефакторинг пересобраны. Фаза C (Mario) НАЧАТА — C1 закрыт, идёт C2.

---

## 0. СРОЧНО: как проверить, что всё на месте (5 сек)

```bash
python -m pytest tests/ -q      # ожидаем: 371 passed
git status                       # рабочий код чист (или известные правки)
git log --oneline -5             # последние коммиты C1 на месте
```

Если `pytest` даёт НЕ 371 — стоп, сначала чиним (см. §5 «Известные проблемы»).

---

## 1. Проект и его цель

- **JumpGame** — пиксельный 2D-платформер (Python + pygame), архитектура MVC + SOLID/OCP/DIP.
- **Цель рефакторинга** — поэтапно привести к эталонной ООП/MVC/SOLID/расширяемости
  (`docs/AUDIT.md`, `docs/SOLID_REVIEW.md`).
- **Новая бизнес-цель** — приложение поддерживает **несколько платформеров**, переключаемых
  в меню. Первый целевой — **клон Mario Bros** (часть ассетов нарисована).
  План: `docs/ROADMAP_MULTI_GAME.md`.

---

## 2. Состояние на конец последней сессии (ЗЕЛЁНОЕ)

- **Тесты:** `371 passed` (pytest tests/ -q) — рефакторинг D1, Фаза A, C1 завершены.
- **Аудит:** `docs/AUDIT.md` — оценка архитектуры **~8,5 / 10**.
- **Документы в `docs/`:**
  - `AUDIT.md` — сводный аудит + скоринг.
  - `FILE_TREE.md` — полная иерархическая структура всех файлов с описанием.
  - `SOLID_REVIEW.md` — разбор ООП/SOLID/MVC пофайлово.
  - `DEVIATIONS.md` — отклонения + план доработки (D1–D7).
  - `ROADMAP_MULTI_GAME.md` — план «несколько платформеров» + клон Mario (фазы A–D).
  - `SESSION_CHECKPOINT.md` — этот файл (передача состояния).

---

## 3. Что реализовано по «многоигровой» цели

### D1 — абстракция игрового режима (СДЕЛАНО)
- **`core/game_mode.py`** — `GameMode` (Protocol) + `ClassicMode`.
- `Game` принимает `services["game_mode"]`; дефолт — `ClassicMode` (обратная совместимость).
- `Game._update` делегирует: `game_mode.process_collisions(player, coins, coin_collected, entities, flag_rect)`.
- Флаг победы — через единый `won_state` (getter/setter) → прокси во внутренний `CollisionDirector`.

### Фаза A — меню и диспетчер игр (СДЕЛАНО, Вариант 2)
- **`core/game_registry.py`** — `GameRegistry`: каталог игр `uid → фабрика`, мета-инфо для меню.
- **`core/game_dispatcher.py`** — `GameDispatcher`: роутер «меню ↔ запуск игры».
- **`views/menu.py`** — экран **SELECT GAME**, навигация ↑/↓/Enter/ESC.
- **`core/game.py`** — `run()` возвращает `"menu"/"quit"`; ESC ведёт в меню (`self.back_to_menu`); `pygame.quit()` убран из `run`.
- **`core/event_bus.py`** — событие `GameEvents.RETURN_TO_MENU`.
- **`main.py`** — собирает `GameRegistry` + `GameDispatcher`; фонты в services.

### Фаза C — клон Mario (НАЧАТА)

#### C1 — скелет `MarioMode` + вторая игра в меню (СДЕЛАНО)
- **`core/game_modes/`** — пакет игровых режимов.
- **`core/game_modes/mario_mode.py`** — `MarioMode(GameMode)`: uid="mario", name="Mario Clone".
  Пока правила = классика (делегирует CollisionDirector). Скелет.
- **`main.py`** — зарегистрирована вторая игра:
  ```python
  registry.register("mario", _make_mario, name="Mario Clone")
  ```
  `_make_mario` строит `Game` с подменённым `game_mode` на `MarioMode(game.collision_director)`.
- **`tests/test_game_modes/test_mario_mode.py`** — 4 теста.
- Меню показывает **2 игры**: Classic Platformer и Mario Clone (Mario пока играет как классика).
- **Балл тестов:** 371 (было 367 → +4).

**⚠️ ВАЖНОЕ правило путаницы импортов (см. §5):**
`GameMode` и `ClassicMode` — из **`core.game_mode`** (един. число).
`MarioMode` — из **`core.game_modes.mario_mode`**.
Никогда не импортируй `GameMode/ClassicMode` из `core.game_modes`.

---

## 4. СЛЕДУЮЩИЙ ШАГ — Фаза C, шаг C2: физика/ввод Mario

> Каждый подшаг: правки «на копирование» → `pytest tests/ -q` (база 371) → коммит.

### C2 — Физика/ввод Mario (СЛЕДУЮЩИЙ)
- [ ] Вынести физику игрока из `models/player.py` в компонент `PlayerPhysics` (см. `DEVIATIONS.md` **D6**).
- [ ] Переменный прыжок (удержание кнопки = выше), skid/трение, управление в воздухе.
- [ ] Ввод — через уже абстрактный `PlayerIntent`.
- [ ] Может, новая JSON-секция физики Mario (другая гравитация/параметры).
- [ ] Тесты физики Mario.

**Нужно для C2:** актуальные `models/player.py` и `models/physics.py`.

### C3 — Объекты мира Mario (после C2)
- [ ] Расширить JSON-схему/`WorldFactory`: трубы (непроходимые препятствия), `?`-блоки (удар снизу), монеты-ряды.

### C4 — Механики Mario (после C3)
- [ ] Прыжок на врага сверху (враг гибнет, игрок подпрыгивает).
- [ ] Удар снизу в блок (вылет монеты/подбрасывание) — через `MarioMode`/collision-логику.

### C5 — Вью/ассеты Mario (после C4)
- [ ] Подключить нарисованные ассеты через `ViewFactory.register`/`SpriteCache.register_source`.
- [ ] Вью Марио и врагов-Goomba/Koopa.

**Правило:** C1 и C2 НЕ объединять в один коммит — сначала зелёный C2, потом дальше.

---

## 5. Известные проблемы / правила работы

### ⚠️ Путаница импортов `game_mode` vs `game_modes` (ЧАСТАЯ ошибка)
- `GameMode`, `ClassicMode` → **`core.game_mode`** (единственное число, файл).
- `MarioMode` → **`core.game_modes.mario_mode`** (множественное, пакет).
- Неверный импорт вызывает `ImportError` — сразу проверяй эту пару.

### Ограничение агента
- **python-агент НЕ запускается**, если в контексте висит большой `jumpgame.zip`
  (превышение лимита ~262k токенов). Поэтому:
  * правки применяет пользователь вручную по кодам из сообщений;
  * архивы НЕ загружаются; коды файлов выдаются для копирования.

### Правило применения правок
1. Агент выдаёт полный код файла/фрагмент → копируем в проект.
2. Прогон `python -m pytest tests/ -q` (база — 371 зелёных).
3. При падении — прислать трейсбэк, агент поправит.
4. Каждый завершённый шаг: коммит + обновление этого checkpoint / AUDIT.md.

### Замечания по коду (на будущее, не блокируют)
- `Game._update` — плотный; кандидат на декомпозицию (см. `DEVIATIONS.md` D2).
- Дубль `level_width` в `_update` (D3) и дубль `_load_level`/`_apply_world` (D4).
- Единый источник `current_level_name` (D5).
- Физика игрока «зашита» в `Player` (D6) — решается в C2.

---

## 6. Полезные команды

```bash
python -m pytest tests/ -q        # 371 passed (целевой статус на текущий момент)
python main.py                    # запуск: SELECT GAME -> Classic / Mario Clone
git add -A && git commit -m "..." # после каждого зелёного шага
git push                          # коммиты были впереди origin/main
```

---

*Обновлять SESSION_CHECKPOINT.md после каждого завершённого шага (C1–C5).*