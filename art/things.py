"""Pictures of things that are not Cards: the Chest, a gold coin and the Trophy."""
import math
import random
from kit import ball, common, mat, pivot, ring, rod, slab
from spells import BLUE

W, D, H = 0.95, 0.62, 0.62  # half the Chest's width and depth, and the height of its box


def _arch(radius, inner=0.0, steps=14):
    """The end of the lid seen from the side: a half round, or a band of one."""
    out = [(radius * math.cos(k / steps * math.pi), radius * math.sin(k / steps * math.pi)) for k in range(steps + 1)]
    return out + [(inner * math.cos(k / steps * math.pi), inner * math.sin(k / steps * math.pi)) for k in range(steps, -1, -1)] if inner else out


def _chest(opened):
    M = common(BLUE)
    dark, moss = mat('dark wood', '#7a4420', 0.7), mat('moss', '#74c23f', 0.7)
    root = pivot('root', (0, 0, 0.0))
    root.rotation_euler = (0, 0, math.radians(-24))
    side = [(-W, 0), (W, 0), (W, H - 0.04), (-W, H - 0.04)]
    for y in (-D, D):
        slab('board', side, 0.12, M['wood'], root, at=(0, y, 0), bevel=0.04)
        for z in (0.21, 0.42):
            slab('groove', [(-W, z - 0.012), (W, z - 0.012), (W, z + 0.012), (-W, z + 0.012)], 0.135, dark, root, at=(0, y, 0), bevel=0.004)
    for x in (-W, W):
        slab('end', [(-D, 0), (D, 0), (D, H - 0.03), (-D, H - 0.03)], 0.12, M['wood'], root, at=(x, 0, 0), rot=(0, 0, math.pi / 2), bevel=0.04)
    slab('floor', [(-W, 0), (W, 0), (W, 0.08), (-W, 0.08)], 2 * D, dark, root)
    for x in (-W, W): # gold corners
        for y in (-D, D):
            slab('corner', [(-0.13, -0.02), (0.13, -0.02), (0.13, H), (-0.13, H)], 0.26, M['gold'], root, at=(x * 0.98, y * 0.97, 0), bevel=0.05)
    for y in (-D, D):
        slab('rim', [(-W - 0.04, H - 0.13), (W + 0.04, H - 0.13), (W + 0.04, H), (-W - 0.04, H)], 0.19, M['gold'], root, at=(0, y, 0), bevel=0.03)
    lid = pivot('lid', (0, D, H), root)
    lid.rotation_euler = (math.radians(-72 if opened else 0), 0, 0)
    turn = (0, 0, math.pi / 2)
    if opened: # the inside of the lid shows
        for k in range(-6, 7):
            slab('plank', _arch(D + 0.04, D - 0.06), W / 6.4, M['wood'] if k % 2 else dark, lid, at=(k * W / 6.5, -D, 0), rot=turn, bevel=0.005)
        for x in (-W, W):
            slab('cap', _arch(D), 0.1, dark, lid, at=(x * 0.97, -D, 0), rot=turn)
    else:
        slab('round', _arch(D + 0.04), 2 * W, M['wood'], lid, at=(0, -D, 0), rot=turn, bevel=0.03)
    for x in (-W, 0, W):
        slab('band', _arch(D + 0.11, D - 0.02), 0.26 if x else 0.3, M['gold'], lid, at=(x * 0.98, -D, 0), rot=turn, bevel=0.03)
    slab('lip', [(-W - 0.04, 0), (W + 0.04, 0), (W + 0.04, 0.12), (-W - 0.04, 0.12)], 0.17, M['gold'], lid, at=(0, -2 * D - 0.02, 0), bevel=0.03)
    shield = [(-0.21, 0.22), (0.21, 0.22), (0.21, -0.06), (0, -0.28), (-0.21, -0.06)]
    slab('lock', shield, 0.16, M['team'], lid if opened else root, at=(0, -2 * D - 0.12, 0.02) if opened else (0, -D - 0.13, H), bevel=0.04)
    ball('stud', (0, -2 * D - 0.21, 0.04) if opened else (0, -D - 0.23, H + 0.02), (0.085, 0.05, 0.085), M['gold'], lid if opened else root)
    for x, y, z, s in ((-0.7, -D - 0.08, 0.03, 0.13), (-0.5, -D - 0.1, 0.0, 0.1), (0.78, -D - 0.06, 0.02, 0.12)):
        ball('moss', (x, y, z), (s * 1.3, s * 0.7, s), moss, root)
    if not opened:
        return
    coin = mat('coin', '#ffc531', 0.25, 0.4, glow=0.25)
    ball('heap', (0, 0, H - 0.2), (0.88, 0.54, 0.34), M['gold'], root)
    r = random.Random(4)
    for k in range(120):
        x, y = r.uniform(-0.78, 0.78), r.uniform(-0.44, 0.44)
        z = H - 0.17 + 0.36 * max(0, 1 - (x / 0.9) ** 2 - (y / 0.6) ** 2) ** 0.5 + r.uniform(-0.05, 0.03)
        c = pivot('coin', (x, y, z), root)
        c.rotation_euler = (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 0)
        rod('disc', (0, 0, -0.022), (0, 0, 0.022), 0.15, coin, c)
        ring('edge', (0, 0, 0.022), 0.12, 0.018, M['gold'], c)


def coin():
    M = common(BLUE)
    face = pivot('root', (0, 0, 1.0))
    face.rotation_euler = (math.radians(68), math.radians(0), math.radians(16))
    shine = mat('shine', '#ffd552', 0.25, 0.3, glow=0.25)
    rod('disc', (0, 0, -0.12), (0, 0, 0.12), 1.0, M['gold'], face)
    ring('edge', (0, 0, 0.12), 0.86, 0.12, shine, face)
    leaf = pivot('leaf', (0, 0, 0.14), face)
    leaf.rotation_euler = (-math.pi / 2, 0, 0)
    pts = [(0.0, 0.62), (0.2, 0.36), (0.46, 0.34), (0.36, 0.08), (0.44, -0.2), (0.12, -0.2), (0.07, -0.58), (-0.07, -0.58), (-0.12, -0.2), (-0.44, -0.2), (-0.36, 0.08), (-0.46, 0.34), (-0.2, 0.36)]
    slab('leaf', pts, 0.12, shine, leaf, bevel=0.03)


def trophy():
    M = common(BLUE)
    root = pivot('root', (0, 0, 0.0))
    rod('foot', (0, 0, 0), (0, 0, 0.2), 0.52, M['wood'], root, 0.46)
    rod('step', (0, 0, 0.2), (0, 0, 0.32), 0.36, M['gold'], root, 0.24)
    rod('stem', (0, 0, 0.3), (0, 0, 0.66), 0.13, M['gold'], root, 0.12)
    ball('knob', (0, 0, 0.5), (0.18, 0.18, 0.1), M['team'], root)
    ball('bowl', (0, 0, 1.08), (0.56, 0.56, 0.48), M['gold'], root)
    rod('cup', (0, 0, 1.08), (0, 0, 1.62), 0.56, M['gold'], root, 0.68)
    ring('lip', (0, 0, 1.62), 0.66, 0.075, M['gold'], root)
    ball('inside', (0, 0, 1.62), (0.6, 0.6, 0.03), mat('inside', '#a85f10', 0.6), root)
    for s in (-1, 1): # antler handles
        pts = [(s * 0.55, 0, 1.0), (s * 0.85, 0, 1.08), (s * 1.02, 0, 1.36), (s * 0.98, 0, 1.75)]
        for a, b, r in zip(pts, pts[1:], (0.09, 0.08, 0.065)):
            rod('antler', a, b, r, M['cream'], root, r * 0.85)
            ball('joint', b, (r * 0.86,) * 3, M['cream'], root)
        rod('tine', pts[1], (s * 1.22, 0, 1.12), 0.06, M['cream'], root, 0.02)
        rod('tine', pts[2], (s * 1.3, 0, 1.5), 0.06, M['cream'], root, 0.02)
    slab('badge', [(-0.2, 0.2), (0.2, 0.2), (0.2, -0.05), (0, -0.26), (-0.2, -0.05)], 0.12, M['team'], root, at=(0, -0.6, 1.24), rot=(-0.12, 0, 0), bevel=0.03)


PICTURES = {'chest': lambda: _chest(False), 'chest-open': lambda: _chest(True), 'coin': coin, 'trophy': trophy}
