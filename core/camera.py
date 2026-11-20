"""ParallaxCamera: scene-following camera with parallax background support.

Design notes (MVC / DIP / OCP friendly):
- The camera now drives BOTH the scene offset (`self.x`) and the parallax
  background offset (`layer_offset` / `apply`).
- `level_width` is optional and injected via `set_level_width` so the same
  constructor signature `ParallaxCamera(screen_width, screen_height)` continues
  to work everywhere (backward compatible).
- `update(player_x)` clamps the scene camera to the level bounds so the world
  stops at both edges instead of scrolling into empty space.
"""


class ParallaxCamera:
    def __init__(self, screen_width, screen_height):
        self.player_x = 0.0
        self.width = screen_width
        self.height = screen_height
        # Scene offset: camera position in world coordinates (left edge of view).
        self.x = 0.0
        self.level_width = 0.0

    def set_level_width(self, level_width):
        """Inject the width of the logical level (world size in px).

        Called by Game after the level is loaded. Optional & backward
        compatible: when absent, the camera simply doesn't clamp (x == player
        follow without boundaries).
        """
        self.level_width = float(level_width or 0.0)
        self._clamp()

    def update(self, player_x):
        self.player_x = float(player_x)
        self._clamp()

    def _clamp(self):
        """Clamp scene camera so the view never leaves the level bounds."""
        max_scroll = max(0.0, self.level_width - self.width)
        self.x = max(0.0, min(self.player_x - self.width / 2.0, max_scroll))

    # --- Parallax background helpers (unchanged API) ---
    def layer_offset(self, factor, repeat_width=None):
        if repeat_width is None:
            repeat_width = self.width
        return -(self.player_x * factor) % repeat_width

    def apply(self, x, factor, repeat_width=None):
        return x + self.layer_offset(factor, repeat_width)

    # --- World <-> screen conversion for the scene ---
    def world_to_screen(self, world_x):
        return world_x - self.x

    @property
    def offset(self):
        """(dx, dy) to apply to any world coordinate when blitting."""
        return (-self.x, 0)
