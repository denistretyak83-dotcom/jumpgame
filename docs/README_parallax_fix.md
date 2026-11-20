# Parallax / Camera Fix — jumpgame (Pygame)

## Problem
On the long `world_2_1` level (floor ~2760 px) the player hit an "invisible
wall" on the right and the world never scrolled — only the first screen was
visible.

Two root causes were confirmed:

### Bug #1 — Player clamped to the SCREEN, not the LEVEL
`models/player.py` clamped the player using `ctx.screen_width` (window width,
a *screen-space* value). Because world coordinates go far beyond 800 px, the
player was stopped at the end of the first screen.

**Fix:** clamp to `ctx.level_width` (the logical world width, rightmost edge
of platforms / flag). Fallback chain: `level_width` → farthest platform right
→ `screen_width`.

### Bug #2 — The scene never scrolled
`views/renderer.py` blitted platforms and entities at their **world**
coordinates with no camera offset. `ParallaxCamera` only moved the background.

**Fix:** the camera now also tracks the player and exposes `camera.x`; all
scene blits subtract that offset (`x - state.camera.x`).

---

## The three edits

1. **`core/camera.py`** — `ParallaxCamera` became a full scene camera:
   - `self.x` (scene offset) + `level_width`, `set_level_width(level_width)`.
   - `update(player_x)` now does `x = clamp(player_x - width/2, 0, level_width - width)`.
   - Background helpers `layer_offset` / `apply` are untouched (backward compat).
   - New `world_to_screen(world_x)` and `offset` property.

2. **`core/context.py`** — `GameContext` gained an optional `level_width=0.0`
   parameter (backward compatible). `core/game.py::_update` computes the level
   width and passes it, plus calls `camera.set_level_width(...)`.

3. **`models/player.py`** — right-edge clamp now uses the LEVEL width.

4. **`views/renderer.py`** — `draw` shifts platforms by `-camera.x`;
   `draw_entities` subtracts `camera.x` when blitting each entity.

Background / HUD / messages are intentionally NOT shifted (they are either
parallaxed internally or drawn in screen space).

---

## How to verify
1. Start on `world_2_1`. Spawn at the left.
2. Run/jump right. The player should keep moving past the first screen width;
   the camera follows and clamps at the level's right edge (~2760 px).
3. Reach the end — the camera stops at the border (no empty space past the
   last platform/flag).
4. Parallax background still moves (it follows `player_x` fractionally).

## Files changed
- `core/camera.py` (full)
- `core/context.py` (full)
- `core/game.py` (`_update` fragment)
- `models/player.py` (`update` fragment)
- `views/renderer.py` (`draw` / `draw_entities` fragments)
