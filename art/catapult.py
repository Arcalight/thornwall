"""The Catapult: a timber frame on four wheels, its arm cocked with a boulder."""
import math
import rig
from kit import ball, blob, box, cloth, common, mat, pivot, ring, rod, slab

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 1.55, 3.6, 0.7, 0.95
PORTRAIT = ('strike', 0, 48)


def build(team):
    M = common(team)
    pale, stone = mat('plank', '#c98d4a', 0.7), mat('stone', '#9d99ad', 0.8, mottle=0.2)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = b = pivot('spin', (0, 0, 0), J['root'])
    for s in (-1, 1):
        box('beam', (s * 0.36, 0, 0.36), (0.075, 0.7, 0.085), M['wood'], b)
        for y in (-0.7, 0.7):
            box('cap', (s * 0.36, y, 0.36), (0.09, 0.05, 0.1), M['gold'], b, bevel=0.02)
        rod('post', (s * 0.36, -0.42, 0.4), (s * 0.32, -0.1, 1.0), 0.07, M['wood'], b)
        rod('post', (s * 0.36, 0.25, 0.4), (s * 0.32, -0.06, 1.0), 0.07, M['wood'], b)
        ball('joint', (s * 0.35, -0.08, 1.0), (0.09, 0.1, 0.1), M['gold'], b)
        for n, y in enumerate((-0.45, 0.47)):
            J[f'wheel{s}{n}'] = w = pivot('wheel', (s * 0.54, y, 0.27), b)
            ring('tyre', (0, 0, 0), 0.22, 0.05, M['wood'], w, height=1.2)
            w_disc = ball('disc', (0, 0, 0), (0.21, 0.21, 0.035), pale, w)
            for k in range(4):
                a = k / 4 * math.pi
                rod('spoke', (math.cos(a) * -0.2, math.sin(a) * -0.2, 0), (math.cos(a) * 0.2, math.sin(a) * 0.2, 0), 0.05, M['wood'], w)
            ball('hub', (0, 0, 0), (0.075, 0.075, 0.09), M['gold'], w)
            J[f'wheel{s}{n}']['rest'] = (0, math.pi / 2, 0)
    for y in (-0.6, -0.2, 0.2, 0.6):
        box('plank', (0, y, 0.38), (0.33, 0.1, 0.05), pale, b, bevel=0.02)
    rod('crossbar', (-0.36, -0.08, 1.0), (0.36, -0.08, 1.0), 0.065, M['wood'], b)
    cloth('banner', (0, -0.72, 0.42), 0.56, 0.3, M['cloth'], M['gold'], b)
    cloth('banner back', (0, 0.72, 0.42), 0.56, 0.3, M['cloth'], M['gold'], b)
    for s in (-1, 1):
        slab('shield', [(-0.17, 0.15), (0.17, 0.15), (0.17, -0.02), (0, -0.2), (-0.17, -0.02)], 0.05, M['team'], b, (s * 0.44, 0.02, 0.62), (0, 0, 1.5708))
        ball('shield boss', (s * 0.48, 0.02, 0.64), (0.035, 0.06, 0.06), M['gold'], b)
    J['arm'] = a = pivot('arm', (0, -0.08, 0.62), b, (-0.95, 0, 0))
    rod('arm', (0, 0, -0.14), (0, 0, 0.92), 0.07, M['wood'], a, 0.05)
    for z in (0.2, 0.32, 0.6):
        ring('rope', (0, 0, z), 0.062, 0.024, M['cream'], a)
    ball('spoon', (0, 0.03, 1.02), (0.2, 0.09, 0.2), M['leather'], a)
    J['rock'] = r = pivot('rock', (0, -0.09, 1.03), a)
    blob('rock', [((0, 0, 0), (0.17, 0.15, 0.16)), ((0.05, -0.03, 0.05), (0.13, 0.13, 0.12)), ((-0.06, 0, -0.04), (0.13, 0.12, 0.12))], stone, r)
    rod('axle', (-0.4, 0, 0), (0.4, 0, 0), 0.05, M['gold'], a)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        for name in J:
            if name.startswith('wheel'):
                J[name].rotation_euler = (i / 8 * math.pi / 4 * 2, math.pi / 2, 0)
        J['spin'].location.z += 0.012 * (i % 2)
        rig.turn(J, 'arm', 0.03 * math.sin(i / 8 * math.tau * 2))
        return
    rig.turn(J, 'arm', [0, -0.1, -0.18, 1.25, 1.05, 0.7, 0.35, 0.08][i])
    J['spin'].rotation_euler.x = [0, 0, -0.03, 0.12, 0.06, 0, 0, 0][i]
    if i > 2:
        J['rock'].scale = (0.001,) * 3
