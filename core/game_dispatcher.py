"""GameDispatcher -- высокоуровневый роутер игр (Фаза A, Вариант 2).

Держит GameRegistry и запускает игры. Меню (views.menu.Menu) выбирает uid;
диспетчер строит Game через фабрику реестра и запускает game.run().
Когда game.run() возвращает "menu" -- возвращаемся в меню (новый цикл).
Когда "quit" -- выходим.

Изолирует каждую игру: Game создаётся заново на каждый запуск.
"""

from core.game_registry import GameRegistry
from views.menu import Menu


class GameDispatcher:
    """Координатор: меню -> выбор -> запуск игры -> возврат в меню."""

    def __init__(self, registry: GameRegistry, screen, font, small_font):
        self.registry = registry
        self.screen = screen
        self.font = font
        self.small_font = small_font

    def run(self) -> None:
        """Главный цикл приложения: меню ↔ игра. Не возвращается (до выхода)."""
        while True:
            menu = Menu(self.screen, self.registry, self.font, self.small_font)
            uid = menu.run()
            if uid is None:
                # ESC/QUIT в меню -> завершаем приложение
                return

            game = self.registry.build(uid)
            status = game.run()
            # status: "menu" -> снова показываем меню; "quit" -> выходим
            if status == "quit":
                return
            # иначе: продолжаем цикл -> снова меню