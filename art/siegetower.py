"""The Siege Tower: a tall timber tower on wheels. Its strike is the ramp coming down."""
import math
import rig
from kit import ball, box, cloth, common, eyes, mat, pivot, ring, rod, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 1.6, 5.0, 1.15, 0.92
PORTRAIT = ('strike', 0, 32)


def build(team):
    M = common(team)
    pale, hide = mat('plank', '#c98d4a', 0.7), mat('hide', '#8a4f2c', 0.9, mottle=0.2)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = b = pivot('spin', (0, 0, 0), J['root'])
    for s in (-1, 1):
        for y in (-0.52, 0.52):
            rod('post', (s * 0.52, y, 0.25), (s * 0.4, y * 0.8, 2.0), 0.075, M['wood'], b, 0.06)
        box('sill', (s * 0.54, 0, 0.3), (0.075, 0.68, 0.09), M['wood'], b)
        for k, z in enumerate((0.52, 0.76, 1.0, 1.24, 1.48)): # planked sides
            box('side', (s * (0.51 - 0.055 * (z - 0.3)), 0, z), (0.035, 0.5 - 0.05 * (z - 0.3), 0.112), pale if k % 2 else hide, b, bevel=0.02)
        slab('shield', [(-0.2, 0.18), (0.2, 0.18), (0.2, -0.02), (0, -0.25), (-0.2, -0.02)], 0.06, M['team'], b, (s * 0.52, 0, 1.12), (0, 0, 1.5708))
        ball('boss', (s * 0.56, 0, 1.14), (0.04, 0.07, 0.07), M['gold'], b)
        for n, y in enumerate((-0.45, 0.45)):
            J[f'wheel{s}{n}'] = w = pivot('wheel', (s * 0.68, y, 0.26), b, (0, math.pi / 2, 0))
            ring('tyre', (0, 0, 0), 0.21, 0.055, M['wood'], w, height=1.3)
            ball('disc', (0, 0, 0), (0.2, 0.2, 0.04), pale, w)
            for k in range(4):
                a = k / 4 * math.pi
                rod('spoke', (math.cos(a) * -0.19, math.sin(a) * -0.19, 0), (math.cos(a) * 0.19, math.sin(a) * 0.19, 0), 0.052, M['wood'], w)
            ball('hub', (0, 0, 0), (0.075, 0.075, 0.1), M['gold'], w)
    for k, z in enumerate((0.45, 0.68, 0.91)):
        box('front', (0, -0.5 + 0.03 * k, z), (0.46, 0.035, 0.108), hide if k % 2 else pale, b, bevel=0.02)
    for k, z in enumerate((0.45, 0.68, 0.91, 1.14, 1.37, 1.55)):
        box('back', (0, 0.5 - 0.03 * k, z), (0.46, 0.035, 0.108), hide if k % 2 else pale, b, bevel=0.02)
    box('floor', (0, 0, 1.02), (0.44, 0.44, 0.04), M['wood'], b)
    box('dark', (0, 0.12, 1.34), (0.36, 0.2, 0.28), M['ink'], b)
    box('roof', (0, 0, 1.72), (0.5, 0.5, 0.06), M['wood'], b)
    for x in (-0.42, -0.14, 0.14, 0.42):
        for y in (-0.44, 0.44):
            box('tooth', (x, y, 1.87), (0.085, 0.05, 0.11), pale, b, bevel=0.02)
    for y in (-0.15, 0.15):
        for x in (-0.44, 0.44):
            box('tooth', (x, y, 1.87), (0.05, 0.085, 0.11), pale, b, bevel=0.02)
    cloth('banner', (0, 0.56, 1.45), 0.5, 0.7, M['cloth'], M['gold'], b)
    rod('pole', (0.36, 0.36, 1.8), (0.36, 0.36, 2.5), 0.03, M['wood'], b)
    slab('flag', [(0, 0), (0.46, -0.12), (0, -0.3)], 0.03, M['team'], b, (0.38, 0.36, 2.48))
    ball('knob', (0.36, 0.36, 2.53), (0.05,) * 3, M['gold'], b)
    for x in (-0.18, 0.18): # helmets of the men inside
        ball('face', (x, -0.12, 1.3), (0.12, 0.11, 0.12), M['skin'], b)
        ball('helm', (x, -0.1, 1.37), (0.14, 0.14, 0.1), M['steel'], b)
        for s in (-1, 1):
            ball('eye', (x + s * 0.045, -0.225, 1.3), (0.02, 0.015, 0.028), M['ink'], b)
    J['ramp'] = r = pivot('ramp', (0, -0.5, 1.02), b)
    for k in range(4):
        box('ramp plank', (-0.315 + 0.21 * k, 0, 0.36), (0.098, 0.035, 0.36), pale if k % 2 else M['wood'], r, bevel=0.02)
    for z in (0.12, 0.58):
        box('ramp bar', (0, -0.045, z), (0.42, 0.025, 0.045), M['gold'], r, bevel=0.015)
    slab('crest', [(-0.16, 0.15), (0.16, 0.15), (0.16, -0.03), (0, -0.2), (-0.16, -0.03)], 0.04, M['team'], r, (0, -0.06, 0.35))
    for x in (-0.3, 0, 0.3):
        spike('hook', (x, -0.02, 0.7), (0, -0.6, 1), 0.04, 0.14, M['steel'], r)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        for k in J:
            if k.startswith('wheel'):
                J[k].rotation_euler = (0, math.pi / 2, 0)
                J[k].rotation_euler.rotate_axis('Z', -i / 8 * math.tau / 4)
        J['spin'].rotation_euler.y = 0.018 * math.sin(i / 8 * math.tau)
        J['spin'].location.z += 0.012 * abs(math.sin(i / 8 * math.tau))
    else: # once down it stays down: the last frame is the one held
        J['ramp'].rotation_euler.x = [0, 0.05, 0.1, 1.2, 1.95, 1.8, 1.9, 1.87][i]
