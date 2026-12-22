"""The Druid: a stag-antlered healer in a leaf cloak, with a living staff."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, slab, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.7, 3.7, 0.95, 1.08
PORTRAIT = ('strike', 1, 20)


def build(team):
    M = common(team)
    leaf, dark, robe = mat('leaf', '#79b83a', 0.7), mat('leaf dark', '#4f8a2c', 0.75), mat('robe', '#c9a06a', 0.85)
    antler, glow, hair, bark = mat('antler', '#f3e2bd', 0.5), mat('glow', '#b8ff6a', 0.3, glow=1.1), mat('hair', '#8a4a22', 0.85, mottle=0.2), mat('bark', '#7a5230', 0.85)
    J = rig.biped(0.38, 0.12, 0.18, (0.28, 0.26), 0.18, 0.38, arms=((-0.35, 0.3), (-0.25, -0.3)), elbows=(-0.9, -0.7))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('robe', [((0, 0, z), (0.35 - 0.24 * (z + 0.17), 0.32 - 0.22 * (z + 0.17), 0.12)) for z in (-0.18, -0.1, -0.03, 0.04, 0.11, 0.18)], robe, hips)
    ring('hem', (0, 0, -0.23), 0.33, 0.04, M['cloth'], hips, squash=0.92)
    ring('belt', (0, 0, 0.15), 0.27, 0.045, dark, hips, squash=0.88)
    slab('tabard', [(-0.12, 0.05), (0.12, 0.05), (0.15, -0.3), (0, -0.4), (-0.15, -0.3)], 0.04, M['cloth'], hips, (0, -0.31, 0.12), (-0.24, 0, 0))
    blob('chest', [((0, 0, 0.1), (0.27, 0.22, 0.22)), ((0, 0, 0.24), (0.26, 0.2, 0.11))], robe, torso)
    for row, (z, r, n) in enumerate(((0.12, 0.37, 11), (0.21, 0.32, 10), (0.29, 0.25, 8))): # a cloak of overlapping leaves
        for k in range(n):
            a = (k + 0.5 * (row % 2)) / n * math.tau
            slab('cloak leaf', [(-0.03, 0.09), (0.03, 0.09), (0.1, -0.02), (0, -0.17), (-0.1, -0.02)], 0.03, (leaf, dark, M['team'])[(k + row) % 3 if row == 1 else (k + row) % 2], torso, (math.sin(a) * r, -math.cos(a) * r * 0.85, z), (-0.55, 0, a))
    ball('face', (0, -0.05, 0.19), (0.245, 0.225, 0.22), M['skin'], head)
    eyes(M, head, -0.255, 0.21, 0.098, 0.045, brow=hair)
    ball('nose', (0, -0.29, 0.145), (0.045, 0.055, 0.04), M['skin'], head)
    blob('hair', [((0, 0.06, 0.24), (0.27, 0.24, 0.22)), ((0, 0.16, 0.04), (0.22, 0.13, 0.2)), ((0, -0.12, 0.38), (0.2, 0.1, 0.07))], hair, head)
    for s in (-1, 1):
        rod('braid', (s * 0.2, -0.12, 0.12), (s * 0.22, -0.2, -0.16), 0.05, hair, head, 0.035)
        ball('braid tie', (s * 0.22, -0.2, -0.15), (0.045,) * 3, M['gold'], head)
        pts = [(s * 0.14, 0.03, 0.4), (s * 0.27, 0.05, 0.56), (s * 0.4, 0.06, 0.68), (s * 0.4, 0.04, 0.9)]
        for a, b, r in zip(pts, pts[1:], (0.05, 0.043, 0.034)):
            rod('antler', a, b, r, antler, head, r * 0.8)
            ball('joint', b, (r * 0.82,) * 3, antler, head)
        rod('tine', pts[1], (s * 0.2, 0.0, 0.78), 0.034, antler, head, 0.012)
        rod('tine', pts[2], (s * 0.58, 0.04, 0.8), 0.034, antler, head, 0.012)
    for k in range(9): # circlet of leaves
        a = k / 9 * math.tau
        slab('crown leaf', [(0, 0.09), (0.05, 0), (0, -0.07), (-0.05, 0)], 0.025, leaf if k % 2 else dark, head, (math.sin(a) * 0.27, 0.03 - math.cos(a) * 0.25, 0.35), (-0.3, 0.6, a))
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('sleeve', [((0, 0, -0.03), (0.11, 0.11, 0.1)), ((0, 0, -0.14), (0.095, 0.095, 0.1))], robe, arm)
        blob('cuff', [((0, 0, -0.03), (0.095, 0.095, 0.08)), ((0, 0.02, -0.12), (0.12, 0.135, 0.07))], robe, fore)
        ring('cuff trim', (0, 0.02, -0.15), 0.115, 0.024, M['cloth'], fore)
        ball('hand', (0, 0, -0.21), (0.075, 0.075, 0.08), M['skin'], fore)
        blob('boot', [((0, -0.06, -0.33), (0.1, 0.16, 0.06)), ((0, 0, -0.22), (0.09, 0.1, 0.12))], M['leather'], leg)
    f = rig.grip(J, 'R', 0.21, -0.1, -0.35)
    tube('staff', [(0, 0.52, -0.05), (0, 0.2, -0.17), (0, -0.2, -0.22), (0, -0.55, -0.23)], 0.052, bark, f)
    for s in (-1, 1): # the top curls round a glowing seed
        tube('curl', [(0, -0.5, -0.23), (s * 0.14, -0.62, -0.23), (s * 0.17, -0.8, -0.22), (s * 0.05, -0.95, -0.2)], 0.045, bark, f)
        ball('sprout', (s * 0.2, -0.78, -0.2), (0.09, 0.05, 0.06), leaf, f)
    J['seed'] = seed = pivot('seed', (0, -0.76, -0.22), f)
    ball('seed', (0, 0, 0), (0.105, 0.12, 0.105), glow, seed)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.45, swing=(0.12, 0.35), sway=0.05)
    else:
        rig.keys(J, i, rig.CAST)
        J['seed'].scale = ([1, 1.2, 1.45, 1.7, 1.5, 1.25, 1.1, 1][i],) * 3
