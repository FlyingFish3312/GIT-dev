import pygame

from engine import Vec3, project_3d
from settings import WIDTH, HEIGHT


# ============================================================
# PARTICLE
# ============================================================

class Particle:

    def __init__(
        self,
        pos,
        vel,
        color,
        life,
        size=4.0,
        glow=True
    ):
        self.pos = Vec3(
            pos.x,
            pos.y,
            pos.z
        )

        self.vel = Vec3(
            vel.x,
            vel.y,
            vel.z
        )

        self.color = color

        self.max_life = life
        self.life = life

        self.size = size
        self.glow = glow

    # --------------------------------------------------------

    def update(self, dt):

        self.pos = self.pos + self.vel * dt

        self.life -= dt

    # --------------------------------------------------------

    def draw(self, surface, cx, cy):

        if self.pos.z <= 10:
            return

        if self.life <= 0:
            return

        projection = project_3d(
            self.pos,
            cx,
            cy
        )

        if not projection:
            return

        (sx, sy), scale = projection

        if not (
            0 <= sx < WIDTH and
            0 <= sy < HEIGHT
        ):
            return

        alpha_factor = max(
            0.0,
            min(
                1.0,
                self.life / self.max_life
            )
        )

        radius = max(
            1,
            int(
                self.size *
                scale *
                alpha_factor
            )
        )

        r = max(
            0,
            min(
                255,
                int(self.color[0] * alpha_factor)
            )
        )

        g = max(
            0,
            min(
                255,
                int(self.color[1] * alpha_factor)
            )
        )

        b = max(
            0,
            min(
                255,
                int(self.color[2] * alpha_factor)
            )
        )

        # ----------------------------------------------------
        # GLOW PARTICLE
        # ----------------------------------------------------

        if self.glow and radius > 2:

            glow_surface = pygame.Surface(
                (radius * 4, radius * 4),
                pygame.SRCALPHA
            )

            pygame.draw.circle(
                glow_surface,
                (
                    r,
                    g,
                    b,
                    int(80 * alpha_factor)
                ),
                (
                    radius * 2,
                    radius * 2
                ),
                radius * 2
            )

            pygame.draw.circle(
                glow_surface,
                (
                    255,
                    255,
                    255,
                    int(200 * alpha_factor)
                ),
                (
                    radius * 2,
                    radius * 2
                ),
                max(
                    1,
                    radius // 2
                )
            )

            surface.blit(
                glow_surface,
                (
                    sx - radius * 2,
                    sy - radius * 2
                ),
                special_flags=pygame.BLEND_ADD
            )

        else:

            pygame.draw.circle(
                surface,
                (r, g, b),
                (sx, sy),
                radius
            )