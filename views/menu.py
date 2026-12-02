"""Menu -- экран выбора игры (Фаза A, Вариант 2).

Полноценный экран, рисуется на pygame-окне до/после запуска Game.run().
Навигация: ↑/↓ — выбор, Enter/Space — запуск, ESC — выход из приложения.
Инкапсулирует рендер списка игр из GameRegistry.

Не знает про особенности конкретных игр -- только список (uid, name).
"""

import pygame

# Основная палитра (в стиле классической ретро-игры)
BG = (16, 16, 32)
FG = (240, 240, 240)
HIGHLIGHT = (255, 200, 60)
ACCENT = (120, 160, 255)


class Menu:
    """Экран переключения платформеров."""

    def __init__(self, screen, registry, font, small_font):
        """screen: pygame.Surface; registry: GameRegistry; font: PygameFont."""
        self.screen = screen
        self.registry = registry
        self.font = font
        self.small_font = small_font
        self.items = registry.items()   # список {uid, name}
        self.selected = 0

    # ------------------------------------------------------------------
    def _clamp_selection(self):
        if not self.items:
            self.selected = 0
            return
        self.selected = self.selected % len(self.items)

    def _draw(self):
        w, h = self.screen.get_size()
        self.screen.fill(BG)

        if not self.items:
            title = self.font.render("No games registered", True, HIGHLIGHT)
            self.screen.blit(title, (w // 2 - title.get_width() // 2, h // 2 - 20))
            hint = self.small_font.render("Press ESC to exit", True, FG)
            self.screen.blit(hint, (w // 2 - hint.get_width() // 2, h // 2 + 20))
            pygame.display.flip()
            return

        # Заголовок
        title = self.font.render("SELECT GAME", True, ACCENT)
        self.screen.blit(title, (w // 2 - title.get_width() // 2, 60))

        # Список игр
        start_y = 180
        row_h = 52
        for i, item in enumerate(self.items):
            color = HIGHLIGHT if i == self.selected else FG
            prefix = "> " if i == self.selected else "  "
            label = self.font.render(f"{prefix}{item['name']}", True, color)
            x = w // 2 - label.get_width() // 2
            y = start_y + i * row_h
            self.screen.blit(label, (x, y))

        # Подсказка
        hint = self.small_font.render(
            "UP/DOWN: select   ENTER: play   ESC: exit", True, (150, 150, 150)
        )
        self.screen.blit(hint, (w // 2 - hint.get_width() // 2, h - 60))

        pygame.display.flip()

    # ------------------------------------------------------------------
    def run(self):
        """Показывает меню, обрабатывает ввод.

        Возвращает:
          - выбранный uid (str) — если игрок выбрал игру и нажал Enter;
          - None — если игрок вышел по ESC (завершить приложение).
        """
        running = True
        while running:
            self._draw()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                    if event.key == pygame.K_DOWN:
                        self.selected += 1
                        self._clamp_selection()
                    elif event.key == pygame.K_UP:
                        self.selected -= 1
                        self._clamp_selection()
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if self.items:
                            return self.items[self.selected]["uid"]
        return None