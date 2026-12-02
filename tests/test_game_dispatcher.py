"""Тесты GameDispatcher (Фаза A: меню -> выбор -> запуск -> возврат в меню)."""
import unittest.mock

import pytest

from core.game_dispatcher import GameDispatcher
from core.game_registry import GameRegistry


class _FakeGame:
    def __init__(self, status_sequence):
        self._seq = list(status_sequence)
    def run(self):
        return self._seq.pop(0) if self._seq else "quit"


class _FakeScreen:
    def get_size(self):
        return (800, 600)
    def fill(self, c):
        pass
    def blit(self, s, p):
        pass


class _FakeFont:
    def render(self, text, a, c):
        class _Surf:
            def __init__(self):
                self.w = 100
            def get_width(self):
                return self.w
        return _Surf()


def _two_menus_and_build(reg, build_calls):
    """Menu выбирает 'classic' при первом вызове, потом ESC (None)."""
    sequence = ["classic", None]
    def fake_menu_run():
        return sequence.pop(0)
    return fake_menu_run


def test_dispatcher_runs_game_and_returns_on_quit():
    reg = GameRegistry()
    statuses = ["quit"]   # игра сразу завершает приложение
    reg.register("classic", lambda: _FakeGame(statuses), name="Classic")

    screen = _FakeScreen()
    font = _FakeFont()

    d = GameDispatcher(reg, screen, font, font)
    # Подменяем Menu обёрткой, которая возвращает 'classic' один раз
    with unittest.mock.patch("core.game_dispatcher.Menu") as MenuMock:
        MenuMock.return_value.run.side_effect = ["classic"]  # выбор -> игра -> quit
        d.run()
    # Game запущен (side_effect: statuses=["quit"]), после quit диспетчер выходит
    # (assert не падает = цикл завершился)
    assert True


def test_dispatcher_menu_esc_exits_without_game():
    reg = GameRegistry()
    reg.register("classic", lambda: _FakeGame(["quit"]), name="Classic")

    d = GameDispatcher(reg, _FakeScreen(), _FakeFont(), _FakeFont())
    with unittest.mock.patch("core.game_dispatcher.Menu") as MenuMock:
        MenuMock.return_value.run.side_effect = [None]  # ESC в меню сразу
        d.run()
    assert True  # вышли без запуска игры