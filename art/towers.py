"""Stonework shared by the Towers."""
import math
import random
from kit import ball, blob, box, cloth, mat, rod, tube


def keep(M, parent, half, height, rim, merlons, banner):
    """A square stone tower. half: half the width of the walls; rim: half the width of the platform."""
    stone, light, dark = mat('wall', '#a9a2c0', 0.85, mottle=0.1), mat('block', '#aaa3c2', 0.85), mat('block dark', '#847da0', 0.85)
    leaf, stem, floor = mat('ivy', '#5fb53c', 0.6), mat('stem', '#3a6e2c', 0.8), mat('floor', '#7d5230', 0.8)
    box('plinth', (0, 0, 0.13), (half + 0.17, half + 0.17, 0.15), dark, parent, bevel=0.08)
    box('walls', (0, 0, height / 2), (half, half, height / 2), stone, parent, bevel=0.14)
    rnd = random.Random(5)
    for face in range(4):
        a = face * math.pi / 2
        for k in range(9):
            x, z = rnd.uniform(-0.75, 0.75) * half, rnd.uniform(0.2, 0.9) * height
            if abs(x) < banner * 0.62 and face == 0:
                continue
            y = -half - 0.005
            box('block', (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z), (0.15, 0.03, 0.075), light if k % 2 else dark, parent, bevel=0.03, rot=(0, 0, a))
    for x in (-1, 1): # corner stones
        for k in range(int(height / 0.32)):
            w = 0.17 if k % 2 else 0.12
            box('corner', (x * (half - w + 0.035), -half + 0.09, 0.4 + k * 0.32), (w, 0.13, 0.125), light, parent, bevel=0.04)
    box('platform', (0, 0, height + 0.02), (rim, rim, 0.13), light, parent, bevel=0.06)
    box('floor', (0, 0, height + 0.14), (rim - 0.16, rim - 0.16, 0.03), floor, parent, bevel=0.01)
    step = 2 * (rim - 0.13) / (merlons - 1)
    for i in range(merlons):
        for j in range(merlons):
            if 0 < i < merlons - 1 and 0 < j < merlons - 1:
                continue
            box('merlon', (-rim + 0.13 + i * step, -rim + 0.13 + j * step, height + 0.29), (0.145, 0.145, 0.17), light, parent, bevel=0.05)
    cloth('banner', (0, -half - 0.05, height - 0.18), banner, height * 0.62, M['cloth'], M['gold'], parent)
    ball('crest', (0, -half - 0.09, height * 0.58), (banner * 0.2, 0.04, banner * 0.2), M['gold'], parent)
    rod('banner rail', (-banner * 0.62, -half - 0.07, height - 0.15), (banner * 0.62, -half - 0.07, height - 0.15), 0.045, M['gold'], parent)
    for s in (-1, 1): # brambles climbing the corners
        pts = [(s * (half - 0.05 + 0.1 * math.sin(k * 1.3)), -half - 0.07, 0.12 + k * height * 0.095) for k in range(8)]
        tube('ivy', pts, 0.045, stem, parent)
        for k, (x, y, z) in enumerate(pts):
            ball('leaf', (x + 0.09 * (-1) ** k, y - 0.03, z + 0.05), (0.1, 0.035, 0.07), leaf, parent, rot=(0, 0.6 * (-1) ** k, 0))
    return height + 0.17
