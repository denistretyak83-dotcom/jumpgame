# SESSION_CHECKPOINT — JumpGame

## Передача сессии (START HERE — читать первым)

Работаем с пиксельным 2D-платформером JumpGame (Python + pygame, MVC).
Ведётся поэтапный рефакторинг архитектуры на соответствие ООП/MVC/SOLID/расширяемости.
Каждый шаг закрывается: правки «на копирование» (архив/агент-python под большой zip не запускается), юнит-тесты, зелёный прогон pytest.

### Важное ограничение агента
- python-агент НЕ запускается, если в контексте висит большой jumpgame.zip
  (превышение лимита ~262k токенов). Поэтому:
  * задачи выполняются по кодам из предыдущих сообщений;
  * правки применяет пользователь вручную и прогоняет pytest;
  * коды изменённых файлов всегда выдаются для копирования, архивы НЕ грузятся.

---

## Состояние проекта на момент конца последней сессии

- Базовый механизм игры готов: ядро, MVC, OCP-реестры поведений
  (walker/chaser/flyer/jumper), JSON-схема уровней (I1) + мигратор, каталог уровней
  по next_level (J2), переходы и рестарт, коллизии, EventBus, FSM игрока.
- **Фаза 7 (SRP-декомпозиция Game + DIP) — ЗАВЕРШЕНА, 5 шагов:**
  1. PlayerFlow (core/player_flow.py) — смерть/респавн/жизни вынесены из Game.
  2. LevelTransition (core/level_transition.py) — каталог уровней и переходы.
  3. GameOverHandler (core/game_over_handler.py) — фейд game-over и рестарт по R.
     В Game остались прокси-свойства game_over/fade_level/fade_direction.
  4. DIP: Game.__init__ принимает services (dict); main.py — Composition Root
     (окно/рендер/звук/ресурсы/фабрика мира собираются там и инжектятся).
  5. Renderer.draw: fat-interface (~12 аргументов) -> RenderState DTO
     (views/render_state.py); Game._draw собирает RenderState и передаёт его.
- Проведён новый аудит архитектуры — **docs/AUDIT.md (v2, оценка ~8,5/10)**.
  Старая редакция оценивала проект ~6,5/10 ДО Фазы 7.
- **Все тесты зелёные:** `pytest tests/ -q` -> **297 passed**.
- Присутствует CI: `.github/workflows/ci.yml` + `release.yml`.

---

## Ключевые файлы (актуальные)

- `main.py` — Composition Root: Settings -> GameLogger -> build_services(...) -> Game(services=...).
- `core/game.py` — оркестратор; DI через services; прокси на game_over_handler;
  _draw собирает RenderState; 297-тестова сеть не должна ломаться.
- `core/player_flow.py`, `core/level_transition.py`, `core/game_over_handler.py` — SRP-сервисы.
- `core/gameplay.py` — CollisionDirector: игровые правила коллизий (счёт/события/смерть/флаг).
- `views/renderer.py` — Renderer; draw(state: RenderState); view_registry (OCP).
- `views/render_state.py` — RenderState (DTO кадра).
- `views/sprite_cache.py`, `views/hud.py`, `views/background.py`, `views/tiles.py`.
- `core/event_bus.py`, `core/state_manager.py`, `core/config.py`, `core/game_services.py`.
- `models/`: player, enemy, factory, collision_system, base_character, player_state,
  enemy_behavior, physics, behaviors, entity, model_state.
- `levels/level_manager.py`, `levels/level_1.json`.
- `tests/`: test_game_flow, test_player_flow, test_level_transition,
  test_game_over_handler, test_game_dip, test_renderer (+ их вспомогательные).


## Как применять правки (памятка)

1. Агент выдаёт полный код файла или фрагмент для замены (копируем в проект).
2. Пользователь применяет правки вручную.
3. Прогон: `python -m pytest tests/ -q` (база — 297 зелёных).
4. При пропуске/падении — прислать трейсбэк, агент поправит.
5. Каждый завершённый шаг фиксируется: коммит + обновление SESSION_CHECKPOINT.md/AUDIT.md.

 