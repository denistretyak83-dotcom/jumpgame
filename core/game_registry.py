"""GameRegistry -- каталог зарегистрированных игр (фабрики services).

Инфраструктура «несколько платформеров» (Фаза A, ROADMAP_MULTI_GAME.md).
Игра регистрируется по строковому uid и предоставляет фабрику, которая
строит новый Game при выборе в меню. Меню переключается по uid.

Пример регистрации:
    registry.register("classic", factory_classic)
    registry.register("mario",   factory_mario)

Где factory_* — Callable[[], Game] (или Callable, возвращающий dict services
для Composition Root). Здесь храним фабрику типа Callable[[], Game].
"""

from typing import Callable

# фабрика игры: без аргументов возвращает готовый Game
GameFactory = Callable[[], object]


class GameRegistry:
    """Реестр uid -> фабрика игры (OCP: добавление игры без правки логики)."""

    def __init__(self):
        self._factories: dict[str, GameFactory] = {}
        self._meta: dict[str, dict] = {}   # uid -> {"name": str, ...}

    def register(self, uid: str, factory: GameFactory, name: str = "") -> None:
        """Регистрирует игру (OCP-точка). name -- читаемое имя для меню."""
        self._factories[uid] = factory
        self._meta[uid] = {"name": name or uid, "uid": uid}

    def get(self, uid: str) -> GameFactory:
        if uid not in self._factories:
            raise KeyError(f"GameRegistry: неизвестная игра '{uid}'")
        return self._factories[uid]

    def build(self, uid: str):
        """Создаёт экземпляр игры по uid (через зарегистрированную фабрику)."""
        return self.get(uid)()

    def items(self):
        """Возвращает список мета-инфо игр для отрисовки меню."""
        # стабильный порядок: по порядку регистрации
        return [self._meta[uid] for uid in self._factories]

    def uids(self) -> list[str]:
        return list(self._factories)

    def contains(self, uid: str) -> bool:
        return uid in self._factories