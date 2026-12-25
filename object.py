import pygame
import random
import math

from engine import Vec3, project_3d

from settings import (
    WIDTH,
    HEIGHT,

    STAR_MIN_X,
    STAR_MAX_X,
    STAR_MIN_Y,
    STAR_MAX_Y,
    STAR_MIN_Z,
    STAR_MAX_Z,
    STAR_RESET_MIN_Z,
    STAR_RESET_MAX_Z,

    PLAYER_START_Z,
    PLAYER_THRUST_ACCEL,
    PLAYER_MAX_SPEED,
    PLAYER_DRAG,
    PLAYER_RADIUS,
    BOOST_MULTIPLIER,

    PLAYER_BOUND_X,
    PLAYER_BOUND_Y,

    ASTEROID_START_Z,
    ASTEROID_MIN_X,
    ASTEROID_MAX_X,
    ASTEROID_MIN_Y,
    ASTEROID_MAX_Y,
    ASTEROID_MIN_RADIUS,
    ASTEROID_MAX_RADIUS,
    ASTEROID_MIN_SPEED,
    ASTEROID_MAX_SPEED,

    PLANET_MIN_X,
    PLANET_MAX_X,
    PLANET_MIN_Y,
    PLANET_MAX_Y,
    PLANET_MIN_Z,
    PLANET_MAX_Z,
    PLANET_MIN_RADIUS,
    PLANET_MAX_RADIUS,
    PLANET_MIN_GRAVITY,
    PLANET_MAX_GRAVITY,
    PLANET_MIN_RANGE,
    PLANET_MAX_RANGE,
    PLANET_MIN_LIFE,
    PLANET_MAX_LIFE,

    ENGINE_PARTICLE_INTERVAL,

    COCKPIT_CYAN,
    HULL_WHITE,
    HULL_DARK,
    GOLD_ACCENT,

    CYAN_GLOW,
    ORANGE_FIRE
)


# ============================================================
# STAR
# ============================================================

class Star3D:

    def __init__(self):
        self.reset(random_z=True)

    def reset(self, random_z=False):

        self.x = random.uniform(
            STAR_MIN_X,
            STAR_MAX_X
        )

        self.y = random.uniform(
            STAR_MIN_Y,
            STAR_MAX_Y
        )

        if random_z:

            self.z = random.uniform(
                STAR_MIN_Z,
                STAR_MAX_Z
            )

        else:

            self.z = random.uniform(
                STAR_RESET_MIN_Z,
                STAR_RESET_MAX_Z
            )

        self.pz = self.z

        self.base_size = random.uniform(
            1.2,
            2.8
        )

    def update(self, dt, speed):

        self.pz = self.z

        self.z -= speed * dt

        if self.z < 20:

            self.reset(
                random_z=False
            )

    def draw(self, surface, cx, cy):

        current = project_3d(
            Vec3(
                self.x,
                self.y,
                self.z
            ),
            cx,
            cy
        )

        previous = project_3d(
            Vec3(
                self.x,
                self.y,
                self.pz
            ),
            cx,
            cy
        )

        if not current or not previous:
            return

        (x1, y1), scale1 = current
        (x2, y2), scale2 = previous

        if not (
            0 <= x1 < WIDTH and
            0 <= y1 < HEIGHT
        ):
            return

        depth_ratio = max(
            0.1,
            min(
                1.0,
                1.0 - (
                    self.z / 2200.0
                )
            )
        )

        brightness = int(
            255 * depth_ratio
        )

        r = max(
            0,
            min(255, brightness)
        )

        g = max(
            0,
            min(
                255,
                int(brightness * 0.95)
            )
        )

        b = max(
            0,
            min(
                255,
                int(brightness * 1.05)
            )
        )

        color = (
            r,
            g,
            b
        )

        thickness = max(
            1,
            int(
                self.base_size *
                scale1 *
                1.2
            )
        )

        if (
            abs(x1 - x2) > 1 or
            abs(y1 - y2) > 1
        ):

            pygame.draw.line(
                surface,
                color,
                (x1, y1),
                (x2, y2),
                thickness
            )

        else:

            pygame.draw.circle(
                surface,
                color,
                (x1, y1),
                thickness
            )


# ============================================================
# PLAYER SHIP
# ============================================================

class PlayerShip3D:

    def __init__(self):

        self.reset()

        self.build_mesh()

    # --------------------------------------------------------

    def reset(self):

        self.world_pos = Vec3(
            0,
            0,
            PLAYER_START_Z
        )

        self.vx = 0.0
        self.vy = 0.0

        self.thrust_accel = (
            PLAYER_THRUST_ACCEL
        )

        self.boost_multiplier = 1.0

        self.max_speed = (
            PLAYER_MAX_SPEED
        )

        self.drag = PLAYER_DRAG

        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0

        self.radius = PLAYER_RADIUS

        self.trail_timer = 0.0

    # --------------------------------------------------------

    def build_mesh(self):

        self.raw_vertices = [

            Vec3(0, -3, 38),

            Vec3(-5, -7, 12),

            Vec3(5, -7, 12),

            Vec3(0, -11, 8),

            Vec3(-28, 4, -18),

            Vec3(28, 4, -18),

            Vec3(-9, 2, -24),

            Vec3(9, 2, -24),

            Vec3(0, 6, -14),

            Vec3(0, -6, -20),

            Vec3(-16, -16, -22),

            Vec3(16, -16, -22),

            Vec3(-8, -2, -18),

            Vec3(8, -2, -18)
        ]

        self.faces = [

            ([0, 3, 1], COCKPIT_CYAN, 0.9),
            ([0, 2, 3], COCKPIT_CYAN, 0.9),

            ([0, 1, 4], HULL_WHITE, 0.5),
            ([0, 5, 2], HULL_WHITE, 0.5),

            ([1, 9, 4], HULL_DARK, 0.3),
            ([2, 5, 9], HULL_DARK, 0.3),

            ([0, 4, 8], HULL_DARK, 0.2),
            ([0, 8, 5], HULL_DARK, 0.2),

            ([4, 6, 8], HULL_WHITE, 0.4),
            ([5, 8, 7], HULL_WHITE, 0.4),

            ([9, 6, 4], HULL_DARK, 0.3),
            ([9, 5, 7], HULL_DARK, 0.3),

            ([6, 7, 8], (40, 45, 55), 0.1),

            ([12, 10, 9], GOLD_ACCENT, 0.6),
            ([13, 9, 11], GOLD_ACCENT, 0.6)
        ]

    # --------------------------------------------------------

    def update(
        self,
        dt,
        planets,
        particles
    ):

        keys = pygame.key.get_pressed()

        ax = 0.0
        ay = 0.0

        is_boosting = (
            keys[pygame.K_SPACE] or
            keys[pygame.K_LSHIFT]
        )

        self.boost_multiplier = (
            BOOST_MULTIPLIER
            if is_boosting
            else 1.0
        )

        accel = (
            self.thrust_accel *
            self.boost_multiplier
        )

        if (
            keys[pygame.K_a] or
            keys[pygame.K_LEFT]
        ):
            ax -= accel

        if (
            keys[pygame.K_d] or
            keys[pygame.K_RIGHT]
        ):
            ax += accel

        if (
            keys[pygame.K_w] or
            keys[pygame.K_UP]
        ):
            ay -= accel

        if (
            keys[pygame.K_s] or
            keys[pygame.K_DOWN]
        ):
            ay += accel

        # ----------------------------------------------------
        # PLANETARY GRAVITY
        # ----------------------------------------------------

        for planet in planets:

            dx = (
                planet.pos.x -
                self.world_pos.x
            )

            dy = (
                planet.pos.y -
                self.world_pos.y
            )

            dist = math.sqrt(
                dx * dx +
                dy * dy
            )

            if (
                dist <
                planet.gravity_range
                and dist > 1
            ):

                force = (
                    planet.gravity_strength /
                    (dist * dist)
                )

                force = min(
                    force,
                    1100.0
                )

                ax += (
                    dx / dist
                ) * force

                ay += (
                    dy / dist
                ) * force

        # ----------------------------------------------------
        # MOVEMENT
        # ----------------------------------------------------

        self.vx += ax * dt
        self.vy += ay * dt

        self.vx *= (
            self.drag **
            (dt * 60)
        )

        self.vy *= (
            self.drag **
            (dt * 60)
        )

        current_max = (
            self.max_speed *
            self.boost_multiplier
        )

        speed = math.hypot(
            self.vx,
            self.vy
        )

        if speed > current_max:

            scale = (
                current_max /
                speed
            )

            self.vx *= scale
            self.vy *= scale

        self.world_pos.x += (
            self.vx * dt
        )

        self.world_pos.y += (
            self.vy * dt
        )

        # ----------------------------------------------------
        # BOUNDARIES
        # ----------------------------------------------------

        if self.world_pos.x < -PLAYER_BOUND_X:

            self.world_pos.x = -PLAYER_BOUND_X

            self.vx *= -0.4

        elif self.world_pos.x > PLAYER_BOUND_X:

            self.world_pos.x = PLAYER_BOUND_X

            self.vx *= -0.4

        if self.world_pos.y < -PLAYER_BOUND_Y:

            self.world_pos.y = -PLAYER_BOUND_Y

            self.vy *= -0.4

        elif self.world_pos.y > PLAYER_BOUND_Y:

            self.world_pos.y = PLAYER_BOUND_Y

            self.vy *= -0.4

        # ----------------------------------------------------
        # BANKING
        # ----------------------------------------------------

        target_roll = (
            self.vx /
            self.max_speed
        ) * 42.0

        target_pitch = (
            self.vy /
            self.max_speed
        ) * 22.0

        self.roll += (
            target_roll -
            self.roll
        ) * min(
            1.0,
            dt * 10.0
        )

        self.pitch += (
            target_pitch -
            self.pitch
        ) * min(
            1.0,
            dt * 10.0
        )

        self.yaw = (
            -self.vx /
            self.max_speed
        ) * 12.0

        # ----------------------------------------------------
        # ENGINE PARTICLES
        # ----------------------------------------------------

        self.trail_timer += dt

        if (
            self.trail_timer >
            ENGINE_PARTICLE_INTERVAL
        ):

            self.trail_timer = 0

            for offset_x in (-9.0, 9.0):

                engine_local = Vec3(
                    offset_x,
                    2,
                    -26
                )

                rotated = (
                    engine_local
                    .rotate_x(self.pitch)
                    .rotate_y(self.yaw)
                    .rotate_z(self.roll)
                )

                world_engine = (
                    self.world_pos +
                    rotated
                )

                particle_velocity = Vec3(
                    random.uniform(-15, 15),
                    random.uniform(-15, 15),
                    -random.uniform(
                        400,
                        750
                    ) * self.boost_multiplier
                )

                color = (
                    CYAN_GLOW
                    if is_boosting
                    else ORANGE_FIRE
                )

                from effects import Particle

                particles.append(
                    Particle(
                        world_engine,
                        particle_velocity,
                        color,
                        life=random.uniform(
                            0.12,
                            0.25
                        ),
                        size=random.uniform(
                            3,
                            6
                        )
                    )
                )

    # --------------------------------------------------------

    def draw(
        self,
        surface,
        cx,
        cy,
        light_dir
    ):

        transformed = []

        for vertex in self.raw_vertices:

            rotated = (
                vertex
                .rotate_x(self.pitch)
                .rotate_y(self.yaw)
                .rotate_z(self.roll)
            )

            world_vertex = (
                self.world_pos +
                rotated
            )

            transformed.append(
                world_vertex
            )

        face_list = []

        for (
            face_indices,
            base_color,
            shininess
        ) in self.faces:

            v0 = transformed[
                face_indices[0]
            ]

            v1 = transformed[
                face_indices[1]
            ]

            v2 = transformed[
                face_indices[2]
            ]

            normal = (
                (v1 - v0)
                .cross(v2 - v0)
                .normalized()
            )

            if normal.z > 0.15:
                continue

            diffuse = max(
                0.0,
                -normal.dot(light_dir)
            )

            lighting = (
                0.25 +
                0.75 * diffuse
            )

            spec = (
                math.pow(
                    max(
                        0.0,
                        -normal.z
                    ),
                    16
                )
                * shininess
                * 150
            )

            r = max(
                0,
                min(
                    255,
                    int(
                        base_color[0] *
                        lighting +
                        spec
                    )
                )
            )

            g = max(
                0,
                min(
                    255,
                    int(
                        base_color[1] *
                        lighting +
                        spec
                    )
                )
            )

            b = max(
                0,
                min(
                    255,
                    int(
                        base_color[2] *
                        lighting +
                        spec
                    )
                )
            )

            average_z = (
                v0.z +
                v1.z +
                v2.z
            ) / 3.0

            face_list.append(
                (
                    average_z,
                    face_indices,
                    (r, g, b)
                )
            )

        face_list.sort(
            key=lambda x: x[0],
            reverse=True
        )

        for (
            _,
            indices,
            color
        ) in face_list:

            points = []

            valid = True

            for index in indices:

                projection = project_3d(
                    transformed[index],
                    cx,
                    cy
                )

                if not projection:

                    valid = False
                    break

                points.append(
                    projection[0]
                )

            if (
                valid and
                len(points) >= 3
            ):

                pygame.draw.polygon(
                    surface,
                    color,
                    points
                )

                pygame.draw.polygon(
                    surface,
                    (
                        max(0, color[0] - 40),
                        max(0, color[1] - 40),
                        max(0, color[2] - 40)
                    ),
                    points,
                    1
                )


# ============================================================
# ASTEROID
# ============================================================

class Asteroid3D:

    def __init__(
        self,
        start_z=ASTEROID_START_Z
    ):

        self.pos = Vec3(

            random.uniform(
                ASTEROID_MIN_X,
                ASTEROID_MAX_X
            ),

            random.uniform(
                ASTEROID_MIN_Y,
                ASTEROID_MAX_Y
            ),

            start_z
        )

        self.base_radius = random.uniform(
            ASTEROID_MIN_RADIUS,
            ASTEROID_MAX_RADIUS
        )

        self.speed = random.uniform(
            ASTEROID_MIN_SPEED,
            ASTEROID_MAX_SPEED
        )

        self.rot_x = random.uniform(
            0,
            360
        )

        self.rot_y = random.uniform(
            0,
            360
        )

        self.rot_z = random.uniform(
            0,
            360
        )

        self.spin = Vec3(

            random.uniform(
                -60,
                60
            ),

            random.uniform(
                -60,
                60
            ),

            random.uniform(
                -60,
                60
            )
        )

        self.passed = False

        self.generate_mesh()

    # --------------------------------------------------------

    def generate_mesh(self):

        self.verts = []

        phi = (
            1.0 +
            math.sqrt(5.0)
        ) / 2.0

        base_coords = [

            (-1, phi, 0),
            (1, phi, 0),

            (-1, -phi, 0),
            (1, -phi, 0),

            (0, -1, phi),
            (0, 1, phi),

            (0, -1, -phi),
            (0, 1, -phi),

            (phi, 0, -1),
            (phi, 0, 1),

            (-phi, 0, -1),
            (-phi, 0, 1)
        ]

        for x, y, z in base_coords:

            vertex = Vec3(
                x,
                y,
                z
            ).normalized()

            perturbation = random.uniform(
                0.72,
                1.28
            )

            self.verts.append(
                vertex *
                (
                    self.base_radius *
                    perturbation
                )
            )

        self.faces = [

            (0, 11, 5),
            (0, 5, 1),
            (0, 1, 7),
            (0, 7, 10),
            (0, 10, 11),

            (1, 5, 9),
            (5, 11, 4),
            (11, 10, 2),
            (10, 7, 6),
            (7, 1, 8),

            (3, 9, 4),
            (3, 4, 2),
            (3, 2, 6),
            (3, 6, 8),
            (3, 8, 9),

            (4, 9, 5),
            (2, 4, 11),
            (6, 2, 10),
            (8, 6, 7),
            (9, 8, 1)
        ]

        self.base_color = random.choice([

            (145, 135, 130),
            (160, 115, 95),
            (110, 120, 135),
            (130, 125, 120)
        ])

    # --------------------------------------------------------

    def update(
        self,
        dt,
        global_speed_bonus=0
    ):

        self.pos.z -= (
            self.speed +
            global_speed_bonus
        ) * dt

        self.rot_x += (
            self.spin.x * dt
        )

        self.rot_y += (
            self.spin.y * dt
        )

        self.rot_z += (
            self.spin.z * dt
        )

    # --------------------------------------------------------

    def draw(
        self,
        surface,
        cx,
        cy,
        light_dir
    ):

        if self.pos.z <= 20:
            return

        transformed = []

        for vertex in self.verts:

            rotated = (
                vertex
                .rotate_x(self.rot_x)
                .rotate_y(self.rot_y)
                .rotate_z(self.rot_z)
            )

            transformed.append(
                self.pos +
                rotated
            )

        face_list = []

        depth_fog = max(
            0.12,
            min(
                1.0,
                1.0 -
                (
                    self.pos.z /
                    2200.0
                )
            )
        )

        for face in self.faces:

            v0 = transformed[
                face[0]
            ]

            v1 = transformed[
                face[1]
            ]

            v2 = transformed[
                face[2]
            ]

            normal = (
                (v1 - v0)
                .cross(v2 - v0)
                .normalized()
            )

            if normal.z > 0.05:
                continue

            diffuse = max(
                0.08,
                -normal.dot(light_dir)
            )

            shade = (
                diffuse *
                depth_fog
            )

            r = max(
                0,
                min(
                    255,
                    int(
                        self.base_color[0] *
                        shade
                    )
                )
            )

            g = max(
                0,
                min(
                    255,
                    int(
                        self.base_color[1] *
                        shade
                    )
                )
            )

            b = max(
                0,
                min(
                    255,
                    int(
                        self.base_color[2] *
                        shade
                    )
                )
            )

            color = (
                r,
                g,
                b
            )

            average_z = (
                v0.z +
                v1.z +
                v2.z
            ) / 3.0

            face_list.append(
                (
                    average_z,
                    face,
                    color
                )
            )

        face_list.sort(
            key=lambda x: x[0],
            reverse=True
        )

        for (
            _,
            indices,
            color
        ) in face_list:

            points = []

            valid = True

            for index in indices:

                projection = project_3d(
                    transformed[index],
                    cx,
                    cy
                )

                if not projection:

                    valid = False
                    break

                points.append(
                    projection[0]
                )

            if (
                valid and
                len(points) >= 3
            ):

                pygame.draw.polygon(
                    surface,
                    color,
                    points
                )

                pygame.draw.polygon(
                    surface,
                    (
                        int(color[0] * 0.7),
                        int(color[1] * 0.7),
                        int(color[2] * 0.7)
                    ),
                    points,
                    1
                )

    # --------------------------------------------------------

    def check_collision(self, player):

        dx = (
            self.pos.x -
            player.world_pos.x
        )

        dy = (
            self.pos.y -
            player.world_pos.y
        )

        dz = (
            self.pos.z -
            player.world_pos.z
        )

        distance = math.sqrt(
            dx * dx +
            dy * dy +
            dz * dz
        )

        return distance < (
            self.base_radius +
            player.radius
        )


# ============================================================
# PLANET
# ============================================================

class Planet3D:

    def __init__(self):

        side = random.choice(
            [-1, 1]
        )

        self.pos = Vec3(

            side *
            random.uniform(
                PLANET_MIN_X,
                PLANET_MAX_X
            ),

            random.uniform(
                PLANET_MIN_Y,
                PLANET_MAX_Y
            ),

            random.uniform(
                PLANET_MIN_Z,
                PLANET_MAX_Z
            )
        )

        self.radius = random.uniform(
            PLANET_MIN_RADIUS,
            PLANET_MAX_RADIUS
        )

        self.gravity_strength = random.uniform(
            PLANET_MIN_GRAVITY,
            PLANET_MAX_GRAVITY
        )

        self.gravity_range = random.uniform(
            PLANET_MIN_RANGE,
            PLANET_MAX_RANGE
        )

        self.color_scheme = random.choice([

            (
                (140, 60, 220),
                (70, 20, 140),
                (200, 140, 255)
            ),

            (
                (40, 160, 220),
                (15, 60, 120),
                (120, 220, 255)
            ),

            (
                (240, 110, 40),
                (120, 40, 15),
                (255, 190, 110)
            )
        ])

        self.ring_tilt = random.uniform(
            20,
            45
        )

        self.life = 0.0

        self.max_life = random.uniform(
            PLANET_MIN_LIFE,
            PLANET_MAX_LIFE
        )

        self.pulse = 0.0

    # --------------------------------------------------------

    def update(self, dt):

        self.life += dt

        self.pulse += (
            dt * 3.5
        )

    # --------------------------------------------------------

    def expired(self):

        return (
            self.life >=
            self.max_life
        )

    # --------------------------------------------------------

    def draw(
        self,
        surface,
        cx,
        cy,
        player
    ):

        projection = project_3d(
            self.pos,
            cx,
            cy
        )

        if not projection:
            return

        (sx, sy), scale = projection

        radius = int(
            self.radius *
            scale
        )

        if radius < 4:
            return

        (
            main_color,
            shadow_color,
            atmosphere_color
        ) = self.color_scheme

        # ----------------------------------------------------
        # GRAVITY FIELD
        # ----------------------------------------------------

        field_radius = int(
            self.gravity_range *
            scale
        )

        field_alpha = max(
            0,
            min(
                255,
                int(
                    35 +
                    15 *
                    math.sin(
                        self.pulse
                    )
                )
            )
        )

        field_surface = pygame.Surface(
            (
                field_radius * 2,
                field_radius * 2
            ),
            pygame.SRCALPHA
        )

        pygame.draw.circle(

            field_surface,

            (
                atmosphere_color[0],
                atmosphere_color[1],
                atmosphere_color[2],
                field_alpha
            ),

            (
                field_radius,
                field_radius
            ),

            field_radius,
            2
        )

        pygame.draw.circle(

            field_surface,

            (
                atmosphere_color[0],
                atmosphere_color[1],
                atmosphere_color[2],
                field_alpha // 2
            ),

            (
                field_radius,
                field_radius
            ),

            int(
                field_radius * 0.7
            ),
            1
        )

        surface.blit(
            field_surface,
            (
                sx - field_radius,
                sy - field_radius
            ),
            special_flags=pygame.BLEND_ADD
        )

        # ----------------------------------------------------
        # PLANET
        # ----------------------------------------------------

        planet_surface = pygame.Surface(
            (
                radius * 2,
                radius * 2
            ),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            planet_surface,
            main_color,
            (
                radius,
                radius
            ),
            radius
        )

        pygame.draw.circle(
            planet_surface,

            (
                shadow_color[0],
                shadow_color[1],
                shadow_color[2],
                220
            ),

            (
                int(radius * 1.25),
                int(radius * 0.85)
            ),

            int(radius * 0.95)
        )

        pygame.draw.circle(
            planet_surface,

            (
                atmosphere_color[0],
                atmosphere_color[1],
                atmosphere_color[2],
                90
            ),

            (
                radius,
                radius
            ),

            radius,

            max(
                1,
                int(radius * 0.08)
            )
        )

        surface.blit(
            planet_surface,
            (
                sx - radius,
                sy - radius
            )
        )

        # ----------------------------------------------------
        # RING
        # ----------------------------------------------------

        ring_width = int(
            radius * 2.8
        )

        ring_height = int(
            ring_width * 0.28
        )

        ring_surface = pygame.Surface(
            (
                ring_width,
                ring_height
            ),
            pygame.SRCALPHA
        )

        pygame.draw.ellipse(

            ring_surface,

            (
                atmosphere_color[0],
                atmosphere_color[1],
                atmosphere_color[2],
                120
            ),

            (
                0,
                0,
                ring_width,
                ring_height
            ),

            max(
                1,
                int(4 * scale)
            )
        )

        rotated_ring = pygame.transform.rotate(
            ring_surface,
            self.ring_tilt
        )

        surface.blit(
            rotated_ring,

            (
                sx -
                rotated_ring.get_width() // 2,

                sy -
                rotated_ring.get_height() // 2
            )
        )