import pygame
import random
import math
import sys

from settings import (
    WIDTH,
    HEIGHT,
    FPS,
    TITLE,

    SPACE_BG,
    STAR_WHITE,
    CYAN_GLOW,
    ORANGE_FIRE,
    DEEP_RED,
    GOLD_ACCENT,

    STAR_COUNT,
    STAR_SPEED,

    ASTEROID_SPAWN_START,
    ASTEROID_MIN_SPAWN,
    ASTEROID_SPEED_INCREASE,

    PLANET_SPAWN_MIN,
    PLANET_SPAWN_MAX,

    CAMERA_SHAKE_INITIAL,
    CAMERA_SHAKE_DECAY,

    CAMERA_PLAYER_X_FACTOR,
    CAMERA_PLAYER_Y_FACTOR,

    FONT,
    HUD_FONT,
    BIG_FONT,
    GLOW_FONT,

    LIGHT_DIRECTION
)

from engine import Vec3

from objects import (
    PlayerShip3D,
    Star3D,
    Asteroid3D,
    Planet3D
)

from effects import Particle


# ============================================================
# PYGAME INITIALIZATION
# ============================================================

pygame.init()
pygame.font.init()

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    TITLE
)

clock = pygame.time.Clock()


# ============================================================
# GAME
# ============================================================

class Game:

    def __init__(self):

        self.running = True

        self.light_dir = (
            Vec3(*LIGHT_DIRECTION)
            .normalized()
        )

        self.reset()

    # --------------------------------------------------------

    def reset(self):

        self.player = (
            PlayerShip3D()
        )

        self.stars = [
            Star3D()
            for _ in range(STAR_COUNT)
        ]

        self.obstacles = []

        self.planets = []

        self.particles = []

        self.score = 0

        self.time_alive = 0.0

        self.obstacle_timer = 0.0

        self.planet_timer = 2.0

        self.game_over = False

        self.cam_shake = 0.0

        self.cam_offset_x = 0.0
        self.cam_offset_y = 0.0

    # --------------------------------------------------------
    # EVENTS
    # --------------------------------------------------------

    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                self.running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    self.running = False

                if (
                    event.key == pygame.K_r
                    and self.game_over
                ):

                    self.reset()

    # --------------------------------------------------------
    # EXPLOSION
    # --------------------------------------------------------

    def trigger_explosion(
        self,
        world_pos
    ):

        self.cam_shake = (
            CAMERA_SHAKE_INITIAL
        )

        for _ in range(90):

            particle_velocity = Vec3(

                random.uniform(
                    -400,
                    400
                ),

                random.uniform(
                    -400,
                    400
                ),

                random.uniform(
                    -300,
                    500
                )
            )

            color = random.choice([

                CYAN_GLOW,
                ORANGE_FIRE,
                GOLD_ACCENT,
                STAR_WHITE
            ])

            self.particles.append(

                Particle(

                    world_pos,

                    particle_velocity,

                    color,

                    life=random.uniform(
                        0.5,
                        1.2
                    ),

                    size=random.uniform(
                        4,
                        9
                    )
                )
            )

    # --------------------------------------------------------
    # UPDATE
    # --------------------------------------------------------

    def update(self, dt):

        # ----------------------------------------------------
        # CAMERA SHAKE
        # ----------------------------------------------------

        if self.cam_shake > 0:

            self.cam_shake = max(
                0.0,
                self.cam_shake -
                dt *
                CAMERA_SHAKE_DECAY
            )

            self.cam_offset_x = random.uniform(
                -self.cam_shake,
                self.cam_shake
            )

            self.cam_offset_y = random.uniform(
                -self.cam_shake,
                self.cam_shake
            )

        else:

            self.cam_offset_x = 0.0
            self.cam_offset_y = 0.0

        # ----------------------------------------------------
        # GAME OVER
        # ----------------------------------------------------

        if self.game_over:

            for particle in self.particles:

                particle.update(dt)

            self.particles = [

                particle
                for particle in self.particles
                if particle.life > 0
            ]

            return

        # ----------------------------------------------------
        # GAME TIME
        # ----------------------------------------------------

        self.time_alive += dt

        difficulty = (
            1.0 +
            self.time_alive /
            25.0
        )

        star_warp_speed = (
            STAR_SPEED *
            self.player.boost_multiplier
        )

        # ----------------------------------------------------
        # STARS
        # ----------------------------------------------------

        for star in self.stars:

            star.update(
                dt,
                star_warp_speed
            )

        # ----------------------------------------------------
        # PLAYER
        # ----------------------------------------------------

        self.player.update(

            dt,

            self.planets,

            self.particles
        )

        # ----------------------------------------------------
        # PARTICLES
        # ----------------------------------------------------

        for particle in self.particles:

            particle.update(dt)

        self.particles = [

            particle
            for particle in self.particles
            if particle.life > 0
        ]

        # ----------------------------------------------------
        # ASTEROID SPAWNING
        # ----------------------------------------------------

        self.obstacle_timer -= dt

        spawn_delay = max(

            ASTEROID_MIN_SPAWN,

            ASTEROID_SPAWN_START /
            difficulty
        )

        if self.obstacle_timer <= 0:

            self.obstacles.append(
                Asteroid3D()
            )

            self.obstacle_timer = (
                spawn_delay
            )

        # ----------------------------------------------------
        # ASTEROIDS
        # ----------------------------------------------------

        speed_bonus = (
            self.time_alive *
            ASTEROID_SPEED_INCREASE
        )

        for asteroid in self.obstacles:

            asteroid.update(
                dt,
                speed_bonus
            )

            # Passed asteroid
            if (
                asteroid.pos.z <
                self.player.world_pos.z
                and
                not asteroid.passed
            ):

                asteroid.passed = True

                self.score += 10

            # Collision
            if asteroid.check_collision(
                self.player
            ):

                self.trigger_explosion(
                    self.player.world_pos
                )

                self.game_over = True

        self.obstacles = [

            asteroid
            for asteroid in self.obstacles
            if asteroid.pos.z > 10
        ]

        # ----------------------------------------------------
        # PLANET SPAWNING
        # ----------------------------------------------------

        self.planet_timer -= dt

        if self.planet_timer <= 0:

            self.planets.append(
                Planet3D()
            )

            self.planet_timer = random.uniform(

                PLANET_SPAWN_MIN,

                PLANET_SPAWN_MAX
            )

        # ----------------------------------------------------
        # PLANETS
        # ----------------------------------------------------

        for planet in self.planets:

            planet.update(dt)

        self.planets = [

            planet
            for planet in self.planets
            if not planet.expired()
        ]

    # --------------------------------------------------------
    # DRAW
    # --------------------------------------------------------

    def draw(self):

        screen.fill(
            SPACE_BG
        )

        # Camera position
        cx = (
            WIDTH // 2
            +
            int(
                self.cam_offset_x
                -
                self.player.vx *
                CAMERA_PLAYER_X_FACTOR
            )
        )

        cy = (
            HEIGHT // 2
            +
            int(
                self.cam_offset_y
                -
                self.player.vy *
                CAMERA_PLAYER_Y_FACTOR
            )
        )

        # ----------------------------------------------------
        # STARFIELD
        # ----------------------------------------------------

        for star in self.stars:

            star.draw(
                screen,
                cx,
                cy
            )

        # ----------------------------------------------------
        # PLANETS
        # ----------------------------------------------------

        for planet in self.planets:

            planet.draw(

                screen,

                cx,
                cy,

                self.player
            )

        # ----------------------------------------------------
        # ASTEROIDS
        # ----------------------------------------------------

        for asteroid in self.obstacles:

            asteroid.draw(

                screen,

                cx,
                cy,

                self.light_dir
            )

        # ----------------------------------------------------
        # PARTICLES
        # ----------------------------------------------------

        for particle in self.particles:

            particle.draw(

                screen,

                cx,
                cy
            )

        # ----------------------------------------------------
        # PLAYER
        # ----------------------------------------------------

        if not self.game_over:

            self.player.draw(

                screen,

                cx,
                cy,

                self.light_dir
            )

        # ----------------------------------------------------
        # HUD
        # ----------------------------------------------------

        self.draw_hud()

        if self.game_over:

            self.draw_game_over()

        pygame.display.flip()

    # --------------------------------------------------------
    # HUD
    # --------------------------------------------------------

    def draw_hud(self):

        pygame.draw.rect(

            screen,

            (30, 45, 75),

            (
                20,
                20,
                240,
                75
            ),

            1,

            border_radius=4
        )

        score_surface = FONT.render(

            f"SCORE  {self.score:05d}",

            True,

            STAR_WHITE
        )

        screen.blit(

            score_surface,

            (
                35,
                30
            )
        )

        time_surface = HUD_FONT.render(

            f"FLIGHT TIME  {self.time_alive:.1f}s",

            True,

            CYAN_GLOW
        )

        screen.blit(

            time_surface,

            (
                35,
                65
            )
        )

        # ----------------------------------------------------
        # SPEED BAR
        # ----------------------------------------------------

        speed_ratio = (

            math.hypot(
                self.player.vx,
                self.player.vy
            )

            /

            (
                self.player.max_speed
                * 1.45
            )
        )

        gauge_width = 160
        gauge_height = 10

        pygame.draw.rect(

            screen,

            (20, 30, 50),

            (
                WIDTH - 190,
                30,
                gauge_width,
                gauge_height
            ),

            border_radius=3
        )

        pygame.draw.rect(

            screen,

            (
                ORANGE_FIRE
                if speed_ratio > 0.8
                else CYAN_GLOW
            ),

            (
                WIDTH - 190,
                30,
                int(
                    gauge_width *
                    speed_ratio
                ),
                gauge_height
            ),

            border_radius=3
        )

        speed_text = HUD_FONT.render(

            "SUBLIGHT VELOCITY",

            True,

            (160, 180, 210)
        )

        screen.blit(

            speed_text,

            (
                WIDTH - 190,
                48
            )
        )

        # ----------------------------------------------------
        # CONTROLS
        # ----------------------------------------------------

        control_text = HUD_FONT.render(

            "WASD / ARROWS : VECTOR THRUST  |  "
            "SPACE / SHIFT : BOOST",

            True,

            (110, 130, 160)
        )

        screen.blit(

            control_text,

            (
                WIDTH // 2 -
                control_text.get_width() // 2,

                HEIGHT - 30
            )
        )

    # --------------------------------------------------------
    # GAME OVER
    # --------------------------------------------------------

    def draw_game_over(self):

        overlay = pygame.Surface(

            (
                WIDTH,
                HEIGHT
            ),

            pygame.SRCALPHA
        )

        overlay.fill(
            (
                4,
                6,
                16,
                210
            )
        )

        screen.blit(
            overlay,
            (0, 0)
        )

        game_over_text = BIG_FONT.render(

            "HULL BREACHED",

            True,

            DEEP_RED
        )

        screen.blit(

            game_over_text,

            (
                WIDTH // 2 -
                game_over_text.get_width() // 2,

                HEIGHT // 2 - 90
            )
        )

        score_text = FONT.render(

            f"FINAL SCORE: {self.score}",

            True,

            STAR_WHITE
        )

        screen.blit(

            score_text,

            (
                WIDTH // 2 -
                score_text.get_width() // 2,

                HEIGHT // 2 + 5
            )
        )

        restart_text = GLOW_FONT.render(

            "PRESS 'R' TO RE-ENGAGE",

            True,

            GOLD_ACCENT
        )

        screen.blit(

            restart_text,

            (
                WIDTH // 2 -
                restart_text.get_width() // 2,

                HEIGHT // 2 + 65
            )
        )

    # --------------------------------------------------------
    # MAIN LOOP
    # --------------------------------------------------------

    def run(self):

        while self.running:

            dt = (
                clock.tick(FPS)
                / 1000.0
            )

            dt = min(
                dt,
                0.05
            )

            self.handle_events()

            self.update(dt)

            self.draw()

        pygame.quit()

        sys.exit()


# ============================================================
# START GAME
# ============================================================

if __name__ == "__main__":

    game = Game()

    game.run()