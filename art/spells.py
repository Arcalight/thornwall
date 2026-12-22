"""Pictures for the three Spells. They have no fighters, only a Card (and a missile or thorns drawn from it)."""
import math
from kit import ball, blob, common, mat, pivot, ring, rod, slab, spike, tube

BLUE = {'main': '#2f7bff', 'dark': '#1f56c4', 'light': '#a9d0ff'}


def arrowrain():
    M = common(BLUE)
    root = pivot('root', (0, 0, 0.9))
    for x, y, z, n in ((-0.55, 0.1, 0.25, 1), (0.05, -0.15, 0.0, 1.1), (0.6, 0.1, 0.3, 1), (-0.25, 0.4, 0.75, 0.9), (0.4, 0.4, 0.9, 0.9)):
        a = pivot('arrow', (x, y, z), root, )
        a.rotation_euler, a.scale = (0, 0.32, 0), (n,) * 3
        rod('shaft', (0, 0, -0.45), (0, 0, 0.55), 0.045, M['wood'], a)
        spike('head', (0, 0, -0.42), (0, 0, -1), 0.13, 0.32, M['steel'], a)
        for k in range(3):
            t = k / 3 * math.tau + 0.5
            slab('feather', [(0.03, 0.55), (0.19, 0.68), (0.19, 0.42), (0.03, 0.25)], 0.03, M['team'], a, rot=(0, 0, t))
        ball('nock', (0, 0, 0.57), (0.055,) * 3, M['gold'], a)


def fireball():
    red, orange, yellow, rock = mat('flame', '#ff4a17', 0.6, glow=0.7), mat('flame mid', '#ff9620', 0.6, glow=0.9), mat('flame core', '#ffe066', 0.5, glow=1.2), mat('ember', '#5a2a20', 0.9)
    root = pivot('root', (0, 0, 0.8))
    way = (-0.62, 0.25, 0.8)
    blob('fire', [((0, 0, 0), (0.52, 0.5, 0.52)), ((-0.25, 0.1, 0.32), (0.4, 0.38, 0.42))], red, root,
         [((x, 0.1, z), (way[0] + dx, way[1], way[2] + dz), n) for x, z, dx, dz, n in ((-0.3, 0.45, 0, 0, 1.0), (0.1, 0.42, 0.35, 0.3, 0.75), (-0.5, 0.1, -0.35, -0.3, 0.75), (-0.05, 0.55, 0.12, 0.2, 0.9), (-0.5, 0.35, -0.2, -0.1, 0.85), (0.36, 0.2, 0.6, 0.1, 0.5), (-0.36, -0.25, -0.6, -0.5, 0.5))])
    blob('mid', [((0.05, -0.18, -0.05), (0.42, 0.4, 0.42)), ((-0.13, -0.16, 0.2), (0.3, 0.3, 0.32))], orange, root, [((-0.15, -0.25, 0.35), way, 0.6), ((0.1, -0.25, 0.3), (-0.2, 0.1, 1), 0.45), ((-0.3, -0.25, 0.1), (-1, 0.1, 0.35), 0.45)])
    blob('core', [((0.09, -0.36, -0.1), (0.29, 0.28, 0.29))], yellow, root, [((0.0, -0.45, 0.08), way, 0.35)])


def bramble():
    M = common(BLUE)
    vine, thorn, berry, leaf = mat('vine', '#3f7d2e', 0.6), mat('thorn', '#efe3b4', 0.4), mat('berry', '#b0309a', 0.2), mat('leaf', '#74c23f', 0.6)
    root = pivot('root', (0, 0, 0.5))
    for k in range(7): # tilted hoops of vine, tangled through each other
        cx, cy, r = 0.42 * math.cos(k * 2.4), 0.3 * math.sin(k * 2.4), 0.42 + 0.05 * (k % 3)
        lean, turn = 0.9 + 0.25 * (k % 3), k * 0.9
        pts = []
        for n in range(13):
            t = n / 12 * math.tau * 0.93 + k
            u, v = r * math.cos(t), r * math.sin(t) * (1 + 0.12 * math.sin(3 * t))
            pts.append((cx + u * math.cos(turn) - v * math.cos(lean) * math.sin(turn), cy + (u * math.sin(turn) + v * math.cos(lean) * math.cos(turn)) * 0.7, v * math.sin(lean) * 0.75))
        tube('vine', pts, 0.085, vine, root)
        for n in range(1, 12):
            x, y, z = pts[n]
            spike('thorn', pts[n], (x - cx, y - cy - 0.25, z + 0.25), 0.05, 0.25, thorn, root)
        x, y, z = pts[4]
        ball('leaf', (x, y - 0.1, z + 0.05), (0.16, 0.05, 0.1), leaf, root, rot=(0.4, 0.5 * (-1) ** k, 0))
        x, y, z = pts[9]
        for dx, dz in ((0, 0), (0.11, 0.04), (0.04, 0.13)):
            ball('berry', (x + dx, y - 0.12, z + dz), (0.085,) * 3, berry, root)



PICTURES = {'arrowrain': arrowrain, 'fireball': fireball, 'bramble': bramble}
