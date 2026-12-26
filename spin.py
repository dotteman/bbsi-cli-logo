"""Perspective projection of the extruded logo for --spin."""
import math

HALF_DEPTH = 7
CAMERA = 175


TURN_FRAMES = 150
REVEAL_FRAMES = 60


def sequence(rows, canvas, colors, separate):
    for i in range(TURN_FRAMES + 1):
        yield spin_frame(rows, i / TURN_FRAMES, canvas, colors)
    for i in range(1, REVEAL_FRAMES + 1):
        t = i / REVEAL_FRAMES
        letters = separate(t, canvas)
        yield spin_frame(letters, 1, canvas, colors, t*t*(3-2*t))


def spin_frame(rows, t, canvas, colors, reveal=0):
    angle = math.tau * t * t * (3 - 2 * t)
    c, s = math.cos(angle), math.sin(angle)
    width, height = len(rows[0]), len(rows)
    face = [['.'] * canvas for _ in rows]
    # Keep the original size head-on. Positive z points toward the viewer.
    focal = CAMERA - HALF_DEPTH
    shades = {}
    for key in 'BCW':
        for layer in range(2 * HALF_DEPTH + 1):
            # Dark walls and a narrow polished bevel along the face.
            light = .32 + .035 * layer + .09 * s
            if layer == 2 * HALF_DEPTH:
                light = 1 - .24 * s*s
            elif layer >= 2 * HALF_DEPTH - 2:
                light = 1.15
            shade = (key, layer)
            colors[shade] = tuple(min(255, round(v * light)) for v in colors[key])
            shades[shade] = shade

    # Walk viewing rays from near to far so the walls remain solid edge-on.
    mid = (height - 1) / 2
    extent = math.ceil(abs(s) * width / 2 + abs(c) * HALF_DEPTH)
    for x in range(canvas):
        u = (x - (canvas - 1) / 2) / focal
        samples = []
        for step in range(2 * extent, -2 * extent - 1, -1):
            depth = step / 2
            distance = CAMERA - depth
            # Ease into an oblique view, keeping the front lettering aligned.
            back = reveal * (HALF_DEPTH - depth)
            distance -= back
            local = u * distance * c - depth * s - back * .25
            z = u * distance * s + depth * c
            if abs(local) >= width / 2 or abs(z) > HALF_DEPTH:
                continue
            source = int(local + width / 2)
            layer = round(HALF_DEPTH + math.copysign(1, c) * z)
            samples.append((source, distance / focal, back / 7, layer))
        for y in range(height):
            for source, ratio, drop, layer in samples:
                sy = round(mid + (y - mid) * ratio - drop)
                if 0 <= sy < height and rows[sy][source] != '.':
                    face[y][x] = shades[rows[sy][source], layer]
                    break
    return face
