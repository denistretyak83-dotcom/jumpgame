from core.event_bus import GameEvents
from models.base_character import BaseCharacter
from models.behaviors import FallDeathBehavior
from models.model_state import ModelVisualData
from models.player_state import IdleState, PlayerStateMachine


class Player(BaseCharacter):
    def __init__(self, x, y, config=None, event_bus=None):
        cfg = config
        death_behavior = None
        if cfg is not None:
            death_behavior = FallDeathBehavior(
                death_cfg=cfg.death,
                screen_height=cfg.screen.height,
            )
        super().__init__(
            x,
            y,
            cfg.player.width,
            cfg.player.height,
            config=cfg,
            event_bus=event_bus,
            death_behavior=death_behavior,
            respawn_behavior=None,
        )

        # ВАЖНО: создаётся ПОСЛЕ super().__init__ (нужны vel_x/on_ground)
        self.state_machine = PlayerStateMachine(IdleState())

    def update(self, dt, ctx=None, intent=None):
        if self.is_dead:
            self.update_death(dt)
            return

        left = int(intent.left) if intent else 0
        right = int(intent.right) if intent else 0
        self.vel_x = (right - left) * self._cfg.player.speed

        if (left ^ right) and left:
            self.facing_left = True
        elif (left ^ right) and right:
            self.facing_left = False

        if intent and intent.jump_pressed and self.on_ground:
            self.vel_y = self._cfg.physics.jump_strength
            self.on_ground = False
            if self.event_bus:
                self.event_bus.emit(GameEvents.PLAYER_JUMP)

        platforms = ctx.platforms if ctx is not None else []
        head_bumped = self.apply_physics(dt, platforms)
        if head_bumped and self.event_bus:
            self.event_bus.emit(GameEvents.PLAYER_BUMP)

        # Левая граница мира — 0
        if self.rect.left < 0:
            self.rect.left = 0

        # Правая граница: приоритет level_width, фолбэк — платформы, иначе экран
        if hasattr(ctx, "level_width") and ctx.level_width and ctx.level_width > 0:
            limit = ctx.level_width
        else:
            if getattr(ctx, "platforms", None):
                limit = max((p.x + p.width for p in ctx.platforms), default=0.0)
            else:
                limit = getattr(ctx, "screen_width", 0.0)
        if self.rect.right > limit:
            self.rect.right = limit

        self.state_machine.handle(self, intent, dt)

    def get_visual_data(self) -> ModelVisualData:
        facing = self.facing_left
        if self.vel_x < 0:
            facing = True
        elif self.vel_x > 0:
            facing = False

        return ModelVisualData(
            x=self.rect.x,
            y=self.rect.y,
            width=self.rect.width,
            height=self.rect.height,
            vel_x=self.vel_x,
            vel_y=self.vel_y,
            on_ground=self.on_ground,
            facing_left=facing,
            is_dead=self.is_dead,
            anim_hint=self.state_machine.get_anim_key(self),  # ← ключ из состояния
        )
