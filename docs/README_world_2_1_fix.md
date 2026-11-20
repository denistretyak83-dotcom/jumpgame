# world_2_1.json - Final compatibility verdict vs. PhysicsComponent (jumpgame / Pygame + MVC)

This run verifies the CURRENT level data against the REAL physics
(models/physics.py -> PhysicsComponent.apply) and Player.update, by actually
simulating the resolver (Gravity 2000, max_fall 1200, jump_strength -650,
ground_tolerance 8, player 32x64, 60 fps, spawn 40,496).

## 1. VERDICT ON THE ORIGINAL HYPOTHESIS
"Player dies / stuck on jump at the start because spawn is inside a platform."

=> REFUTED for the CURRENT file. The previous fixes already removed the trigger.

Concrete checks that all PASS with the real resolver:
- Spawn feet: spawn.y(496) + player.h(64) = 560 == floor top(560). Sits ON floor.
- spawn rect (40..72, 496..560) does NOT overlap ANY collidable platform.
- No collidable platform is a ceiling above spawn (nothing above player top 496).
- Floor is CONTINUOUS x=-100..1380 (two abutting segments, same top 560,
  first starts at x=-100 <= 0). No seam, no gap -> no fell_out at start.
- Simulated idle / walk right / single jump from spawn: 0 falls, no death.
  Jump apex ~y=405, lands back, on_ground held every frame.
- Brick ledge (x520..616, y512..560): you MUST jump onto it (blocks run at
  floor level) - jump-on-top and cross work, no embed, no fall-through.
- Pipe lip (x700..756, y480..504) is the ONLY collidable pipe part; the pipe
  body (y504..560) is decor(collidable=false). Jump onto the lip works.

## 2. REMAINING (LATENT) WEAKNESS IN PhysicsComponent.apply - CONFIRMED
The resolver has NO branch for "already INSIDE a platform with vel_y in
[-0.5, 0.5]" (no push-out). Confirmed by simulation:
  * A player dropped inside a solid block with vel_y=0 is NOT pushed out.
    on_ground flickers every frame but the player does NOT fall through as
    long as some platform top stays under the feet.
  * Horizontal clamp (`rect.right = p.left` / `rect.left = p.right`) has no
    "was the player already within the platform's x-range" guard. When a
    collidable lip/ledge OVERHANGS the floor at a height less than the player
    is tall, the clamp PINS the player against its left face; because
    `rect.x += vel_x*dt` keeps advancing the left edge, the rect collapses
    (right stays pinned, left grows -> left > right, invalid box).
    For the CURRENT level this appears only at the pipe lip when walking
    under it (blocked, not fatal). It is NOT a death; on_ground stays True.

So: the engine weakness EXISTS, but the current 4-collidable-platform geometry
does not expose it as "jump = death". It WOULD bite the moment someone authors
a filled/castle block or an overhanging ledge with bottom below the player's
top at the position where the player tries to walk under it, or re-introduces
the old underground/tunnel blocks.

## 3. WHAT (if anything) TO CHANGE IN THE DATA
Nothing is REQUIRED: current data is sufficient for the resolver.
Optional robustness (authoring rules going forward):
- Keep standable platforms as thin rects whose TOP is the surface; land from
  above (resolver lands only when vel_y > 0.5 and rect.top < p.top).
- Never let a collidable platform's bottom hang over the floor with a gap
  smaller than the player's height where the player must walk (creates the
  compress/rect-collapse path). Prefer the current "lip-in-platforms,
  body-in-decor" split for pipes.
- Real collidable castles must be hollow (thin wall rects + doorway gap), not
  filled rectangles. Never place spawn or a run lane inside any platform rect.

## 4. PREFERRED FIXES
(a) DATA ONLY: none required for current level. Avoid filled blocks and
    low-overhang ledges (rules above).
(b) OPTIONAL engine hardening (author's risk; do not change data semantics):
    add one branch so that, when the vertical pass finds the player inside a
    platform and vel_y is ~0, it pops the player out gently instead of
    relying entirely on horizontal clamp. Minimal snippet:

    def apply(self, entity, dt, platforms):
        head_bumped = False
        if entity.is_dead: return head_bumped
        if not hasattr(entity,"rect"): return head_bumped
        if not entity.on_ground:
            entity.vel_y += self._gravity*dt
            if entity.vel_y > self._max_fall: entity.vel_y = self._max_fall
        entity.rect.y += int(entity.vel_y*dt)
        for p in platforms:
            if entity.rect.intersects(p):
                if entity.vel_y > 0.5 and entity.rect.top < p.top:
                    entity.rect.bottom = p.top; entity.vel_y = 0
                    entity.on_ground = True
                elif entity.vel_y < -0.5 and entity.rect.top < p.bottom:
                    entity.rect.top = p.bottom; entity.vel_y = 0
                    head_bumped = True
                elif -0.5 <= entity.vel_y <= 0.5:
                    # inside a body with ~no vertical speed: pop out to the
                    # nearest side instead of leaving the entity buried.
                    if entity.rect.centerx < p.left:
                        entity.rect.right = p.left
                    elif entity.rect.centerx > p.right:
                        entity.rect.left = p.right
                    elif entity.rect.centery <= p.top:
                        entity.rect.bottom = p.top; entity.on_ground = True
                    else:
                        entity.rect.top = p.bottom; head_bumped = True
                    entity.vel_y = 0
        entity.rect.x += int(entity.vel_x*dt)
        for p in platforms:
            if entity.rect.intersects(p):
                if entity.vel_x > 0: entity.rect.right = p.left
                elif entity.vel_x < 0: entity.rect.left = p.right
        self.update_grounded(entity, platforms)
        return head_bumped

    The extra `elif` only fires when the entity is buried at ~zero vertical
    speed, which cannot happen on normal top-landings, so normal gameplay is
    unaffected. Verify it against your own tile/animation assumptions before
    adopting.

## 5. VERIFICATION RUN SUMMARY (this session)
spawn feet 560 = floor top             : PASS
spawn overlaps any platform            : NONE
ceiling above spawn                    : NONE
floor starts <= 0 / continuous         : PASS (-100..300 + 300..1380, no gap)
idle/walk/jump at start => fell        : 0
brick ledge jumped onto & crossed      : PASS
pipe lip jumped onto                   : PASS
pipe walk-under (lip overhang)         : blocked by horizontal clamp - not fatal
filled-block embed (engine weakness)   : confirmed latent, not triggered in file

==> dataset: OK as-is. No data edit required this session. File re-saved
    unchanged except meta.note. Optional engine snippet in section 4 only.
