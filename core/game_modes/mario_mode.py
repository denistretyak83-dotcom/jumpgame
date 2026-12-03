"""MarioMode -- игровой режим клона Mario Bros (Фаза C, шаг C1).

Реализует интерфейс GameMode (core/game_modes.py). На шаге C1 правила
упрощены и поведенно совпадают с классикой (монета/враг/флаг) -- цель шага
закрепить СКЕЛЕТ: чтобы уже существовала вторая игра, регистрируемая в
меню, и структура для будущих размещений физики (C2), объектов (C3) и
механик (C4).

Файл вынесен в подпакет core/game_modes/, чтобы жанры разрастались
отдельными модулями, не засоряя core/game_modes.py.
"""

from typing import Any

from core.game_mode import GameMode


class MarioMode(GameMode):
    """Режим платформера Mario. Пока: правила 1-в-1 с классикой (C1)."""

    uid = "mario"
    name = "Mario Clone"

    def __init__(self, collision_director):
        # Пока переиспользуем ТОТ ЖЕ CollisionDirector (классические правила).
        # В C4 заменим на mario-специфичный (прыжок на врага, ?-блоки).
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
        # C1: делегируем классическому директору (низкий риск).
        # C4: переписать правила -- прыжок на врага сверху, удар в блок.
        self.director.process(player, coins, coin_collected, entities, flag_rect)