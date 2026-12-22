"""The Beehive: a straw skep on a flowered stand, with a few bees always about."""
import math
from kit import ball, blob, box, cloth, common, mat, pivot, ring, rod, slab
from bee import bee
import rig

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, LOOP, TURNS = 8, 0, 1, 3.4, 0.75, 1.0, 1.1, (0,)
PORTRAIT = ('walk', 1, 0)


def build(team):
    M = common(team)
    straw, band, honey, leaf = mat('straw', '#f0b440', 0.85, mottle=0.18), mat('straw band', '#b97a24', 0.85), mat('honey', '#ff9d1c', 0.12, glow=0.15), mat('leaf', '#6fae35', 0.8)
    pale = mat('plank', '#c98d4a', 0.7)
    J = {'root': pivot('root', (0, 0, 0))}
    b = J['root']
    blob('grass', [((0, 0, 0.0), (0.72, 0.62, 0.1))], leaf, b, [((math.sin(a) * 0.62, -math.cos(a) * 0.52, 0.03), (math.sin(a), -math.cos(a), 0.9), 0.17) for a in (k / 11 * math.tau for k in range(11))])
    for x, y in ((-0.4, -0.3), (0.4, -0.3), (-0.4, 0.3), (0.4, 0.3)):
        rod('leg', (x, y, 0), (x * 0.9, y * 0.9, 0.36), 0.065, M['wood'], b)
    box('table', (0, 0, 0.37), (0.58, 0.48, 0.055), pale, b)
    cloth('cloth', (0, -0.5, 0.38), 0.62, 0.3, M['cloth'], M['gold'], b)
    for k, (z, r) in enumerate(((0.5, 0.45), (0.64, 0.475), (0.78, 0.45), (0.92, 0.39), (1.05, 0.3), (1.16, 0.18))): # coils of straw
        ring('coil', (0, 0, z), r - 0.075, 0.095, straw if k % 2 == 0 else band, b, height=0.9)
        rod('inside', (0, 0, z - 0.09), (0, 0, z + 0.09), max(0.05, r - 0.06), straw, b)
    ball('top', (0, 0, 1.24), (0.1, 0.1, 0.1), M['team'], b)
    ball('door', (0, -0.44, 0.6), (0.14, 0.07, 0.13), M['ink'], b)
    ring('door rim', (0, -0.455, 0.6), 0.135, 0.035, M['wood'], b, tilt=1.45)
    blob('honey', [((0.24, -0.36, 0.83), (0.12, 0.07, 0.09)), ((0.27, -0.4, 0.69), (0.05, 0.04, 0.12)), ((0.17, -0.4, 0.74), (0.045, 0.04, 0.1))], honey, b)
    for x, y, c in ((-0.55, -0.42, M['light']), (0.58, -0.4, M['cream']), (0.68, 0.05, M['light']), (-0.68, 0.0, M['cream'])):
        for k in range(5):
            ball('petal', (x + 0.06 * math.cos(k * 1.257), y, 0.2 + 0.06 * math.sin(k * 1.257)), (0.045, 0.02, 0.045), c, b)
        ball('middle', (x, y - 0.02, 0.2), (0.035, 0.025, 0.035), M['gold'], b)
        rod('stem', (x, y, 0), (x, y, 0.17), 0.018, leaf, b)
    for n in range(3):
        J[f'bee{n}'] = p = pivot(f'bee{n}', (0, 0, 0), b)
        J.update({f'{k}{n}': v for k, v in bee(M, p, 0.5).items()})
    return J


def pose(J, action, i):
    rig.rest(J)
    for n in range(3):
        a = (i / 8 + n / 3) * math.tau
        J[f'bee{n}'].location = (0.68 * math.sin(a), -0.6 * math.cos(a), 0.95 + 0.22 * math.sin(a * 2 + n) + 0.12 * n)
        J[f'bee{n}'].rotation_euler = (0, 0, a + 1.5708)
        for s, side in ((-1, 'R'), (1, 'L')):
            J[f'wing{side}{n}'].rotation_euler = (0, s * (0.7 if (i + n) % 2 else -0.3), 0)
