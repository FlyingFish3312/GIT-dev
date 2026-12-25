import pygame

# ============================================================
# DISPLAY
# ============================================================

WIDTH = 1280
HEIGHT = 720
FPS = 60

TITLE = "LAST THRUST: 2.5D HYPERDRIVE"
FOV = 500


# ============================================================
# COLORS
# ============================================================

SPACE_BG = (3, 5, 14)

STAR_WHITE = (240, 245, 255)
CYAN_GLOW = (50, 210, 255)
ORANGE_FIRE = (255, 120, 20)
PURPLE_NEBULA = (130, 60, 210)
DEEP_RED = (235, 45, 45)

HULL_WHITE = (225, 230, 240)
HULL_DARK = (90, 100, 120)
COCKPIT_CYAN = (100, 230, 255)
GOLD_ACCENT = (255, 195, 40)


# ============================================================
# PLAYER
# ============================================================

PLAYER_START_Z = 320

PLAYER_THRUST_ACCEL = 1250.0
PLAYER_MAX_SPEED = 700.0
PLAYER_DRAG = 0.972
PLAYER_RADIUS = 24.0

BOOST_MULTIPLIER = 1.45


# ============================================================
# STARFIELD
# ============================================================

STAR_COUNT = 240

STAR_MIN_X = -1400
STAR_MAX_X = 1400

STAR_MIN_Y = -800
STAR_MAX_Y = 800

STAR_MIN_Z = 200
STAR_MAX_Z = 2200

STAR_RESET_MIN_Z = 1900
STAR_RESET_MAX_Z = 2300

STAR_SPEED = 700.0


# ============================================================
# ASTEROIDS
# ============================================================

ASTEROID_START_Z = 2200

ASTEROID_MIN_X = -750
ASTEROID_MAX_X = 750

ASTEROID_MIN_Y = -420
ASTEROID_MAX_Y = 420

ASTEROID_MIN_RADIUS = 22
ASTEROID_MAX_RADIUS = 48

ASTEROID_MIN_SPEED = 320
ASTEROID_MAX_SPEED = 520

ASTEROID_SPAWN_START = 0.85
ASTEROID_MIN_SPAWN = 0.28

ASTEROID_SPEED_INCREASE = 7.5


# ============================================================
# PLANETS
# ============================================================

PLANET_MIN_X = 420
PLANET_MAX_X = 680

PLANET_MIN_Y = -260
PLANET_MAX_Y = 260

PLANET_MIN_Z = 400
PLANET_MAX_Z = 950

PLANET_MIN_RADIUS = 90
PLANET_MAX_RADIUS = 160

PLANET_MIN_GRAVITY = 140000
PLANET_MAX_GRAVITY = 220000

PLANET_MIN_RANGE = 340
PLANET_MAX_RANGE = 520

PLANET_MIN_LIFE = 9.0
PLANET_MAX_LIFE = 14.0

PLANET_SPAWN_MIN = 5.5
PLANET_SPAWN_MAX = 9.5


# ============================================================
# PLAYER BOUNDARIES
# ============================================================

PLAYER_BOUND_X = 420.0
PLAYER_BOUND_Y = 230.0


# ============================================================
# PARTICLES
# ============================================================

ENGINE_PARTICLE_INTERVAL = 0.015


# ============================================================
# CAMERA
# ============================================================

CAMERA_SHAKE_INITIAL = 28.0
CAMERA_SHAKE_DECAY = 45.0

CAMERA_PLAYER_X_FACTOR = 0.04
CAMERA_PLAYER_Y_FACTOR = 0.04


# ============================================================
# LIGHTING
# ============================================================

LIGHT_DIRECTION = (0.4, -0.7, -0.6)


# ============================================================
# FONTS
# ============================================================

pygame.font.init()

FONT = pygame.font.Font(None, 34)
HUD_FONT = pygame.font.Font(None, 24)
BIG_FONT = pygame.font.Font(None, 86)
GLOW_FONT = pygame.font.Font(None, 42)