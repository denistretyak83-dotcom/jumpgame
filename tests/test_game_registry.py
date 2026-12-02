"""Тесты GameRegistry (Фаза A: реестр игр для переключения)."""
import pytest

from core.game_registry import GameRegistry


class _FakeGame:
    def __init__(self, name):
        self.name = name
        self.ran = 0
    def run(self):
        self.ran += 1
        return "menu"


def test_register_and_get():
    reg = GameRegistry()
    factory = lambda: _FakeGame("a")
    reg.register("classic", factory, name="Classic Platformer")
    assert reg.contains("classic")
    game = reg.build("classic")
    assert game.name == "a"


def test_items_returns_meta():
    reg = GameRegistry()
    reg.register("classic", lambda: _FakeGame("a"), name="Classic")
    reg.register("mario", lambda: _FakeGame("b"), name="Mario Clone")
    metas = reg.items()
    assert [m["uid"] for m in metas] == ["classic", "mario"]
    assert metas[0]["name"] == "Classic"
    assert metas[1]["name"] == "Mario Clone"


def test_unknown_uid_raises():
    reg = GameRegistry()
    with pytest.raises(KeyError):
        reg.build("nope")