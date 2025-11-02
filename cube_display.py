import pygame
import math
import serial

# ------------------- Serial Configuration -------------------
PORT = "COM22"  # update this port as needed
BAUD = 9600
ser = serial.Serial(PORT, BAUD, timeout=1)

# ------------------- Pygame Window Setup -------------------
WIDTH, HEIGHT = 800, 600
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Wireless 3D Cube Control")
clock = pygame.time.Clock()

# ------------------- Cube Geometry -------------------
vertices = [
    [-1, -1, -1], [1, -1, -1],
    [1,  1, -1], [-1, 1, -1],
    [-1, -1,  1], [1, -1,  1],
    [1,  1,  1], [-1, 1,  1]
]

faces = [
    (0, 1, 2, 3), (4, 5, 6, 7),
    (0, 1, 5, 4), (2, 3, 7, 6),
    (1, 2, 6, 5), (0, 3, 7, 4)
]

colors = [
    (255, 70, 70), (70, 255, 70),
    (70, 70, 255), (255, 255, 70),
    (70, 255, 255), (255, 70, 255)
]

SCALE = 100
CENTER_X, CENTER_Y = WIDTH // 2, HEIGHT // 2

# ------------------- Helper Functions -------------------
def rotate(v, ax, ay, az):
    """Rotate a 3D point around X, Y, Z axes"""
    x, y, z = v
    cosx, sinx = math.cos(ax), math.sin(ax)
    cosy, siny = math.cos(ay), math.sin(ay)
    cosz, sinz = math.cos(az), math.sin(az)

    # Rotate around X
    y, z = y * cosx - z * sinx, y * sinx + z * cosx
    # Rotate around Y
    x, z = x * cosy + z * siny, -x * siny + z * cosy
    # Rotate around Z
    x, y = x * cosz - y * sinz, x * sinz + y * cosz

    return x, y, z

def project(v):
    """Convert 3D coordinates to 2D projection"""
    x, y, z = v
    factor = SCALE / (z + 5)
    return int(x * factor + CENTER_X), int(-y * factor + CENTER_Y)

# ------------------- Main Loop -------------------
angle_x = angle_y = angle_z = 0.0
running = True

while running:
    screen.fill((20, 20, 20))

    # Read serial data
    if ser.in_waiting:
        try:
            data = ser.readline().decode("utf-8").strip()
            parts = data.split(";")
            if len(parts) == 6:
                ax, ay, az, gx, gy, gz = map(int, parts)
                # convert accelerometer data to angles (degrees → radians)
                angle_x = math.radians(ax / 16384 * 90)
                angle_y = math.radians(ay / 16384 * 90)
                angle_z = math.radians(az / 16384 * 90)
        except:
            pass

    # Apply rotation to each vertex
    rotated = [rotate(v, angle_x, angle_y, angle_z) for v in vertices]

    # Sort faces by depth (Painter's Algorithm)
    depth = []
    for i, f in enumerate(faces):
        z_avg = sum(rotated[v][2] for v in f) / 4
        depth.append((z_avg, i))
    depth.sort(reverse=True)

    # Draw faces
    for _, i in depth:
        f = faces[i]
        points = [project(rotated[v]) for v in f]
        pygame.draw.polygon(screen, colors[i], points)
        pygame.draw.polygon(screen, (0, 0, 0), points, 2)

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
ser.close()
