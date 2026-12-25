import math

from settings import WIDTH, HEIGHT, FOV


# ============================================================
# 3D VECTOR
# ============================================================

class Vec3:
    """
    Lightweight 3D vector class.

    Used for:
        - positions
        - velocities
        - rotations
        - directions
        - lighting
    """

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def __add__(self, other):
        return Vec3(
            self.x + other.x,
            self.y + other.y,
            self.z + other.z
        )

    def __sub__(self, other):
        return Vec3(
            self.x - other.x,
            self.y - other.y,
            self.z - other.z
        )

    def __mul__(self, scalar):
        return Vec3(
            self.x * scalar,
            self.y * scalar,
            self.z * scalar
        )

    def dot(self, other):
        return (
            self.x * other.x +
            self.y * other.y +
            self.z * other.z
        )

    def cross(self, other):
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )

    def length(self):
        return math.sqrt(
            self.x * self.x +
            self.y * self.y +
            self.z * self.z
        )

    def normalized(self):
        length = self.length()

        if length == 0:
            return Vec3(0, 0, 1)

        return Vec3(
            self.x / length,
            self.y / length,
            self.z / length
        )

    def rotate_x(self, angle):
        rad = math.radians(angle)

        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        return Vec3(
            self.x,
            self.y * cos_a - self.z * sin_a,
            self.y * sin_a + self.z * cos_a
        )

    def rotate_y(self, angle):
        rad = math.radians(angle)

        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        return Vec3(
            self.x * cos_a + self.z * sin_a,
            self.y,
            -self.x * sin_a + self.z * cos_a
        )

    def rotate_z(self, angle):
        rad = math.radians(angle)

        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        return Vec3(
            self.x * cos_a - self.y * sin_a,
            self.x * sin_a + self.y * cos_a,
            self.z
        )


# ============================================================
# 3D → 2D PERSPECTIVE PROJECTION
# ============================================================

def project_3d(v, cx=WIDTH // 2, cy=HEIGHT // 2):
    """
    Converts a 3D world coordinate into a 2D screen coordinate.
    """

    if v.z <= 1:
        return None

    scale = FOV / v.z

    screen_x = cx + int(v.x * scale)
    screen_y = cy + int(v.y * scale)

    return (screen_x, screen_y), scale


# ============================================================
# LIGHT DIRECTION
# ============================================================

LIGHT_DIR = Vec3(0.4, -0.7, -0.6).normalized()