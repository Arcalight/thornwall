"""The Owl Mage: a horned owl on the wing, holding a globe of frost. The walk is its wingbeat."""
import math
import rig
from kit import ball, blob, cloth, common, mat, pivot, ring, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, LOOP = 8, 8, 1, 3.4, 0.6, 1.0, 1.3
PORTRAIT = ('walk', 1, 12)


def build(team):
    M = common(team)
    coat, dark, pale = mat('owl', '#8c80bd', 0.8, mottle=0.2), mat('owl dark', '#574a86', 0.8), mat('owl pale', '#efe6f5', 0.8)
    amber, frost, ice = mat('amber', '#ffc21f', 0.2, glow=0.4), mat('frost', '#7fdcff', 0.15, glow=0.9), mat('ice', '#e4faff', 0.15, glow=0.8)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0, 0.5), J['spin'], (0.08, 0, 0))
    blob('body', [((0, 0.02, 0), (0.33, 0.29, 0.37)), ((0, 0, 0.25), (0.3, 0.26, 0.2))], coat, b)
    blob('breast', [((0, -0.13, 0.0), (0.24, 0.19, 0.28))], pale, b)
    cloth('stole', (0, -0.325, 0.1), 0.24, 0.42, M['cloth'], M['gold'], b, lean=0.1)
    cloth('cape', (0, 0.3, 0.27), 0.5, 0.6, M['cloth'], M['gold'], b, lean=0.32)
    ring('collar', (0, 0, 0.27), 0.27, 0.065, M['team'], b, squash=0.92)
    ball('brooch', (0, -0.3, 0.25), (0.065, 0.045, 0.065), M['gold'], b)
    J['head'] = h = pivot('head', (0, -0.02, 0.36), b)
    blob('head', [((0, 0, 0.15), (0.34, 0.29, 0.25))], coat, h, [((s * 0.17, -0.06, 0.32), (s * 0.75, -0.1, 1), 0.3) for s in (-1, 1)])
    for s in (-1, 1):
        ball('disc', (s * 0.145, -0.22, 0.16), (0.165, 0.09, 0.165), pale, h)
        ball('iris', (s * 0.14, -0.285, 0.165), (0.105, 0.05, 0.105), amber, h)
        ball('pupil', (s * 0.13, -0.325, 0.165), (0.055, 0.025, 0.06), M['ink'], h)
        ball('glint', (s * 0.13 - 0.025, -0.345, 0.195), (0.02, 0.015, 0.02), M['white'], h)
        ball('brow', (s * 0.16, -0.265, 0.285), (0.17, 0.06, 0.045), dark, h, rot=(0.2, s * -0.35, s * 0.25))
        side = 'R' if s < 0 else 'L'
        J['wing' + side] = w = pivot('wing' + side, (s * 0.27, 0.04, 0.2), b)
        blob('wing', [((s * 0.16, 0, 0), (0.22, 0.1, 0.085)), ((s * 0.4, 0.03, 0), (0.22, 0.12, 0.06))], coat, w)
        for k in range(6):
            n = 0.46 - k * 0.035
            slab('feather', [(0, 0.06), (s * n * 0.85, 0.055), (s * n, 0), (s * n * 0.85, -0.055), (0, -0.06)], 0.028, dark if k % 2 else coat, w, (s * (0.42 - k * 0.075), 0.06, -0.02), (1.5708, 0, s * (0.15 + k * 0.26)))
        ball('claw', (s * 0.09, -0.24, -0.34), (0.055, 0.1, 0.05), M['gold'], b)
    spike('beak', (0, -0.27, 0.11), (0, -0.8, -0.8), 0.055, 0.15, M['gold'], h)
    J['orb'] = o = pivot('orb', (0, -0.36, -0.36), b)
    ball('orb', (0, 0, 0), (0.15, 0.15, 0.15), frost, o)
    for k in range(6):
        a = k / 6 * math.tau
        spike('shard', (0, 0, 0), (math.cos(a), -0.35, math.sin(a)), 0.05, 0.25, ice, o)
    return J


def pose(J, action, i):
    rig.rest(J)
    beat = math.sin(i / 8 * math.tau)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['wing' + side].rotation_euler = (0, -s * (0.05 + 0.6 * beat), 0)
    J['spin'].location.z -= 0.06 * beat
    if action == 'strike':
        f = rig.follow(1, 0, -0.6)[i]
        rig.turn(J, 'body', 0.3 * f)
        J['orb'].location.y -= 0.25 * max(0, f)
        J['orb'].scale = (1 + 0.45 * abs(f),) * 3
