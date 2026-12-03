"""GameMode -- интерфейс игрового режима (Strategy/OCP/DIP).

Базис для поддержки нескольких платформеров (см. ROADMAP_MULTI_GAME.md).
Каждый жанр -- отдельный режим, реализующий свои правила коллизий.
Сейчас есть только ClassicMode (текущая логика, поведение 1-в-1).
Будущий MarioMode реализует свои правила (прыжок на врага, ?-блоки и т.д.).

Game._update не вызывает CollisionDirector напрямую -- он делегирует
активному режиму через game_modes.process_collisions(...). Конкретные
правила живут в реализации режима.
"""

from typing import Protocol


class GameMode(Protocol):
    """Интерфейс режима игры (жанра)."""

    uid: str        # "classic" | "mario" (для меню/реестра игр)
    name: str       # читаемое имя

    @property
    def won(self) -> bool:
        """Флаг победы (после process_collisions)."""
        ...

    @won.setter
    def won(self, value: bool) -> None:
        ...

    def process_collisions(
        self,
        player,
        coins,
        coin_collected,
        entities,
        flag_rect,
    ) -> None:
        """Применить правила коллизий жанра за кадр."""
        ...


class ClassicMode:
    """Классический платформер: монета(+очко) / враг(смерть) / флаг(победа).

    Содержит текущую логику CollisionDirector (см. core/gameplay.py).
    Поле `won` доступно для обратной совместимости (Game читает коллизии уже
    после process_collisions). uid/name нужны меню переключения игр.
    """

    uid = "classic"
    name = "Classic Platformer"

    def __init__(self, collision_director):
        self.director = collision_director

    @property
    def won(self) -> bool:
        return self.director.won

    @won.setter
    def won(self, value: bool) -> None:
        self.director.won = value

    def process_collisions(
        self,
        player,
        coins,
        coin_collected,
        entities,
        flag_rect,
    ) -> None:
        # Делегируем прежнему CollisionDirector (правила 1-в-1)
        self.director.process(player, coins, coin_collected, entities, flag_rect)