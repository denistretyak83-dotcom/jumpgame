"""Тесты MarioMode (Фаза C, C1): скелет режима клона Mario."""
import pytest

from core.game_modes.mario_mode import MarioMode
from core.state_manager import GameState, StateManager


# --- Фейки ---
class _FakeDirector:
    def __init__(self):
        self.won = False
        self.processed = None

    def process(self, player, coins, coin_collected, entities, flag_rect):
        self.processed = (player, coins, coin_collected, entities, flag_rect)


class _FakePlayer:
    pass


def test_mario_mode_uid_and_name():
    mode = MarioMode(_FakeDirector())
    assert mode.uid == "mario"
    assert mode.name == "Mario Clone"


def test_mario_mode_proxies_won():
    director = _FakeDirector()
    mode = MarioMode(director)
    mode.won = True
    assert director.won is True
    assert mode.won is True


def test_mario_mode_is_game_mode_instance():
    # GameMode -- Protocol без @runtime_checkable: isinstance на нём запрещён.
    # Проверяем контракт через присутствие метода process_collisions и полей uid/name.
    from core.game_mode import GameMode  # тип отражаем для сигнатуры (не используется в isinstance)
    mode = MarioMode(_FakeDirector())
    assert callable(getattr(mode, "process_collisions"))
    assert getattr(mode, "uid", None) == "mario"
    assert getattr(mode, "name", None) == "Mario Clone"

def test_mario_mode_process_delegates_to_director():
    director = _FakeDirector()
    mode = MarioMode(director)
    player = _FakePlayer()
    coins = [object()]
    coin_collected = [False]
    entities = [object()]
    flag = object()
    mode.process_collisions(player, coins, coin_collected, entities, flag)
    assert director.processed == (player, coins, coin_collected, entities, flag)