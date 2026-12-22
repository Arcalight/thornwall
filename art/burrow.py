"""The Rabbit Burrow: a grassy mound with a timbered door and a rabbit looking out."""
import math
import random
import rabbit
import rig
from kit import ball, blob, box, common, mat, pivot, ring, rod, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, LOOP, TURNS = 8, 0, 1, 3.9, 0.7, 0.95, 0.45, (0,)
PORTRAIT = ('walk', 2, 0)


def build(team):
    M = common(team)
    earth, grass, tuft = mat('earth', '#a06a38', 0.9, mottle=0.2), mat('grass', '#5fae35', 0.85, mottle=0.12), mat('tuft', '#7ccb45', 0.8)
    hole = mat('hole', '#1d0f12', 1.0)
    J = {'root': pivot('root', (0, 0, 0))}
    b = J['root']
    blob('mound', [((0, 0.05, 0.12), (0.98, 0.82, 0.42)), ((0, 0.12, 0.42), (0.72, 0.6, 0.42))], earth, b)
    blob('turf', [((0, 0.16, 0.5), (0.74, 0.62, 0.42)), ((-0.6, 0.12, 0.3), (0.36, 0.45, 0.28)), ((0.6, 0.12, 0.3), (0.36, 0.45, 0.28)), ((0, 0.5, 0.25), (0.75, 0.4, 0.35))], grass, b)
    ball('doorway', (0, -0.62, 0.32), (0.36, 0.2, 0.37), hole, b)
    for k in range(9): # timber arch
        a, d = math.pi * k / 9, math.pi * (k + 1) / 9
        rod('arch', (0.4 * math.cos(a), -0.74, 0.3 + 0.42 * math.sin(a)), (0.4 * math.cos(d), -0.74, 0.3 + 0.42 * math.sin(d)), 0.075, M['wood'], b)
    for s in (-1, 1):
        rod('jamb', (s * 0.4, -0.76, 0), (s * 0.4, -0.74, 0.32), 0.08, M['wood'], b)
    box('step', (0, -0.86, 0.05), (0.44, 0.13, 0.06), mat('stone', '#9d99ad', 0.8), b)
    rnd = random.Random(2)
    for k in range(26):
        a, r = rnd.uniform(0, math.tau), rnd.uniform(0.1, 0.62)
        x, y = r * math.cos(a), 0.18 + r * 0.85 * math.sin(a)
        z = 0.5 + 0.4 * math.sqrt(max(0, 1 - (x / 0.76) ** 2 - ((y - 0.16) / 0.64) ** 2))
        for t in (-0.35, 0, 0.35):
            spike('grass', (x, y, z - 0.02), (t, -0.15, 1), 0.028, 0.15, tuft, b)
    for x, y, z, c in ((-0.45, -0.12, 0.8, 'white'), (0.32, -0.2, 0.84, 'light'), (0.55, 0.1, 0.72, 'white')):
        for k in range(5):
            a = k / 5 * math.tau
            ball('petal', (x + 0.05 * math.cos(a), y - 0.03, z + 0.05 * math.sin(a)), (0.035, 0.02, 0.035), M[c], b)
        ball('pollen', (x, y - 0.05, z), (0.03, 0.02, 0.03), M['gold'], b)
    rod('pole', (0.62, 0.05, 0.5), (0.62, 0.05, 1.65), 0.04, M['wood'], b)
    ball('pole top', (0.62, 0.05, 1.68), (0.06,) * 3, M['gold'], b)
    J['flag'] = pivot('flag', (0.62, 0.05, 1.6), b)
    slab('flag', [(0, 0), (0, -0.38), (0.26, -0.3), (0.52, -0.36), (0.45, -0.17), (0.52, 0.02), (0.26, -0.04)], 0.03, M['team'], J['flag'])
    J['peek'] = pivot('peek', (0, -0.62, 0.05), b)
    J['rabbit'] = rabbit.build(team)
    J['rabbit']['root'].parent = J['peek']
    return J


def pose(J, action, i):
    R = J['rabbit']
    a = i / 8 * math.tau
    rig.rest(R)
    J['flag'].rotation_euler = (0, 0, 0.25 * math.sin(a))
    J['peek'].location = (0, -0.6 - 0.1 * math.sin(a), 0.02 + 0.04 * max(0, math.sin(a)))
    R['head'].rotation_euler = (0, 0, 0.45 * math.cos(a))
    R['earR'].rotation_euler.y += 0.2 * max(0, math.sin(2 * a))
