"""
tools/build_world_2_1.py
========================
Проверка и загрузка уровня "World 2-1" (Super Mario Bros) для платформера 'jumpgame'
(Pygame, MVC, DIP). Уровень воссоздан по визуальной схеме, НЕ извлечён из ROM.

Этот скрипт НЕ зависит от pygame и выполняет ЧИСТУЮ проверку данных:
  1) Грузит levels/world_2_1.json
  2) Применяет схему уровня/врага (аналог levels/level_schema.validate_level)
  3) Строит объекты уровня через LevelManager-совместимый пайплайн
     (LevelData / LevelBuilder с entity_factories) и выводит резюме.

Запуск:
    python tools/build_world_2_1.py [путь_к_world_2_1.json]
(по умолчанию ищет в levels/world_2_1.json относительно корня репозитория)

WHY this exists:
  - Убедиться, что JSON валиден до того, как он попадёт в реальную игру.
  - Показать совместимость с CollisionDirector/LevelManager (flag_rect, coins,
    enemies, Platform.rect/.style).
"""

import json
import sys
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List

# ---------------------------------------------------------------------------
# 1. Схема уровня/врага (соответствует document'у levels/level_schema.py)
# ---------------------------------------------------------------------------
VALID_BEHAVIORS = {"walker", "chaser", "flyer", "jumper", "enemy"}
REQUIRED_LEVEL_KEYS = ("player_spawn", "platforms", "flag")
REQUIRED_ENEMY_KEYS = ("x", "y", "left", "right", "type")

class SchemaError(Exception):
    pass

def validate_platform(p: Dict[str, Any]) -> None:
    if not {"x", "y", "w", "h", "style"} <= set(p):
        raise SchemaError(f"Platform missing keys: {({'x','y','w','h','style'} - set(p))}")
    for k in ("x", "y", "w", "h"):
        if not isinstance(p[k], (int, float)):
            raise SchemaError(f"Platform.{k} must be numeric, got {p[k]!r}")
    if not isinstance(p.get("style"), str):
        raise SchemaError("Platform.style must be a string")

def validate_enemy(e: Dict[str, Any]) -> None:
    if not set(REQUIRED_ENEMY_KEYS) <= set(e):
        raise SchemaError(f"Enemy missing keys: {set(REQUIRED_ENEMY_KEYS) - set(e)}")
    if e.get("behavior", "enemy") not in VALID_BEHAVIORS:
        raise SchemaError(f"Enemy.behavior {e.get('behavior')!r} not in {VALID_BEHAVIORS}")
    for k in ("x", "y", "left", "right"):
        if not isinstance(e[k], (int, float)):
            raise SchemaError(f"Enemy.{k} must be numeric")

def validate_level(raw: Dict[str, Any]) -> None:
    if not set(REQUIRED_LEVEL_KEYS) <= set(raw):
        raise SchemaError(f"Level missing keys: {set(REQUIRED_LEVEL_KEYS) - set(raw)}")
    if not isinstance(raw["player_spawn"], dict) or not {"x", "y"} <= set(raw["player_spawn"]):
        raise SchemaError("player_spawn must be {x, y}")
    if not isinstance(raw["platforms"], list) or not isinstance(raw["coins"], list):
        raise SchemaError("platforms/coins must be lists")
    for p in raw["platforms"]:
        validate_platform(p)
    for c in raw["coins"]:
        if not {"x", "y", "w", "h"} <= set(c):
            raise SchemaError(f"Coin missing keys: {({'x','y','w','h'} - set(c))}")
    for e in raw.get("enemies", []):
        validate_enemy(e)
    if not isinstance(raw["flag"], dict) or not {"x", "y", "w", "h"} <= set(raw["flag"]):
        raise SchemaError("flag must be {x, y, w, h}")

# ---------------------------------------------------------------------------
# 2. Построение уровня через LevelManager-совместимый пайплайн
# ---------------------------------------------------------------------------
@dataclass
class RectPos:
    x: float; y: float; w: float; h: float

@dataclass
class Platform:
    rect: RectPos; style: str
    def __post_init__(self):
        # pygame.Rect-substitute: keep numeric attrs
        pass

@dataclass
class LevelData:
    name: str
    next_level: Any
    player_spawn: RectPos
    platforms: List[Platform]
    coins: List[RectPos]
    enemies: List[Any]
    flag_rect: RectPos
    underground: Dict[str, Any] = field(default_factory=dict)

class LevelBuilder:
    def __init__(self, entity_factories: Dict[str, Callable]):
        self.factories = entity_factories
    def build(self, raw: Dict[str, Any]) -> LevelData:
        validate_level(raw)
        spawn = {k: raw["player_spawn"][k] for k in ("x", "y")}  # point, not rect
        # flag через factories["flag"]; platform через factories["platform"]
        flag = self.factories["flag"](raw["flag"])
        plats = [self.factories["platform"](p) for p in raw["platforms"]]
        coins = [self.factories["coin"](c) for c in raw["coins"]]
        enemies = [self.factories["enemy"](e) for e in raw.get("enemies", [])]
        return LevelData(name=raw.get("name"), next_level=raw.get("next_level"),
                         player_spawn=spawn, platforms=plats, coins=coins,
                         enemies=enemies, flag_rect=flag,
                         underground=raw.get("underground", {}))

class LevelManager:
    def __init__(self, project_root: str, entity_factories: Dict[str, Callable]):
        self.root = project_root
        self.factories = entity_factories
        self.builder = LevelBuilder(entity_factories)
        self._cache = {}
    def load_level(self, name: str) -> LevelData:
        if name in self._cache:
            return self._cache[name]
        path = os.path.join(self.root, "levels", f"{name}.json")
        with open(path) as f:
            raw = json.load(f)
        level = self.builder.build(raw)
        self._cache[name] = level
        return level

def default_factories():
    def mk_platform(p): return Platform(rect=RectPos(p["x"], p["y"], p["w"], p["h"]), style=p["style"])
    def mk_flag(f):    return RectPos(f["x"], f["y"], f["w"], f["h"])
    def mk_coin(c):    return RectPos(c["x"], c["y"], c["w"], c["h"])
    def mk_enemy(e):   return dict(e)
    return {"platform": mk_platform, "flag": mk_flag, "coin": mk_coin, "enemy": mk_enemy}

# ---------------------------------------------------------------------------
# 3. Совместимость с CollisionDirector (проверка ожидаемого формата)
# ---------------------------------------------------------------------------
def check_collision_compat(level: LevelData):
    report = []
    # level.flag_rect как цель
    assert level.flag_rect is not None and hasattr(level.flag_rect, "x")
    report.append(f"flag_rect: x={level.flag_rect.x} y={level.flag_rect.y} (цель уровня)")
    # coins list RectPosition
    assert all(hasattr(c, "x") and hasattr(c, "y") for c in level.coins)
    report.append(f"coins: {len(level.coins)} RectPosition (patible с CollisionDirector)")
    # enemies list
    assert all(isinstance(e, dict) and e.get("type") == "enemy" for e in level.enemies)
    report.append(f"enemies: {len(level.enemies)} x {len({e['behavior'] for e in level.enemies})} behavior(ов)")
    # platforms с .rect и .style
    styles = sorted({p.style for p in level.platforms})
    report.append(f"platform styles: {styles}")
    return "\n".join(report)

# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    target = argv[0] if argv else None
    root = os.getcwd()
    # попробуем найти проект-корень (где лежит levels/)
    if target is None and os.path.isdir("levels"):
        target = "levels/world_2_1.json"

    if target is None:
        # ищем по дереву от cwd вверх
        base = os.path.abspath(".")
        while True:
            cand = os.path.join(base, "levels", "world_2_1.json")
            if os.path.exists(cand):
                target = cand; root = base; break
            parent = os.path.dirname(base)
            if parent == base: raise FileNotFoundError("world_2_1.json not found")
            base = parent
    else:
        if not os.path.isabs(target):
            target = os.path.join(root, target)

    with open(target) as f:
        raw = json.load(f)

    # 1) Чистая валидация
    validate_level(raw)
    print("[1] validate_level: OK (прошёл схему)")

    # 2) Построение через LevelManager
    lm = LevelManager(os.path.dirname(os.path.dirname(target)), default_factories())
    level = LevelBuilder(default_factories()).build(raw)
    print("[2] LevelBuilder.build(raw): OK")
    print(f"      name={level.name!r} next_level={level.next_level!r}")
    print(f"      platforms={len(level.platforms)} coins={len(level.coins)} enemies={len(level.enemies)}")
    print(f"      player_spawn=({level.player_spawn["x"]},{level.player_spawn["y"]})")

    # 3) Совместимость с CollisionDirector
    print("[3] CollisionDirector-совместимость:")
    for line in check_collision_compat(level).splitlines():
        print("      "+line)

    # 4) underground секция = дополнительное поле (документировано)
    ug = raw.get("underground", {})
    print(f"[4] underground секция: enabled={ug.get('enabled')} theme={ug.get('style_theme')} "
          f"platforms={len(ug.get('platforms', []))} coins={len(ug.get('coins', []))}")
    print("\nГотово: уровень World 2-1 валиден и готов к загрузке через игра.")

if __name__ == "__main__":
    main()
