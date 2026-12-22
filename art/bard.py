"""The Bard: a feathered hat, a striped doublet and a lute that is never quiet."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, slab

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.75, 3.4, 0.8, 1.04
PORTRAIT = ('strike', 2, 24)


def build(team):
    M = common(team)
    hair, lute, pale, hose = mat('hair', '#d9772b', 0.85, mottle=0.2), mat('lute', '#c9752b', 0.3), mat('lute top', '#f5cf8a', 0.45), mat('hose', '#fff0d2', 0.8)
    J = rig.biped(0.42, 0.115, 0.13, (0.27, 0.27), 0.17, 0.39, arms=((-0.55, 0.15), (-0.7, -0.35)), elbows=(-1.25, -1.35))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('breeches', [((0, 0, 0.02), (0.235, 0.21, 0.13)), ((-0.11, 0, -0.07), (0.14, 0.15, 0.11)), ((0.11, 0, -0.07), (0.14, 0.15, 0.11))], M['cloth'], hips)
    ring('belt', (0, 0, 0.1), 0.215, 0.04, M['gold'], hips, squash=0.88)
    blob('doublet', [((0, 0, 0.12), (0.24, 0.2, 0.21)), ((0, 0, 0.24), (0.235, 0.185, 0.1))], M['cloth'], torso)
    for x in (-0.13, 0, 0.13):
        slab('stripe', [(-0.025, 0.16), (0.025, 0.16), (0.025, -0.15), (-0.025, -0.15)], 0.03, M['cream'], torso, (x, -0.2 + abs(x) * 0.25, 0.13), (-0.08, 0, x * 1.6))
    ring('ruff', (0, 0, 0.33), 0.165, 0.055, M['white'], torso, height=0.7)
    slab('cape', [(-0.24, 0.3), (0.24, 0.3), (0.36, -0.34), (0, -0.42), (-0.36, -0.34)], 0.045, M['deep'], torso, (0, 0.23, 0.02), (0.22, 0, 0))
    ball('face', (0, -0.05, 0.19), (0.235, 0.215, 0.215), M['skin'], head)
    eyes(M, head, -0.245, 0.215, 0.09, 0.044, brow=hair)
    ball('nose', (0, -0.28, 0.15), (0.04, 0.055, 0.04), M['skin'], head)
    ball('smile', (0, -0.25, 0.075), (0.07, 0.03, 0.028), M['ink'], head)
    blob('hair', [((0, 0.07, 0.2), (0.26, 0.21, 0.22)), ((0, 0.14, 0.05), (0.22, 0.13, 0.13))], hair, head, [((s * 0.22, -0.03, 0.08), (s, -0.2, -0.6), 0.17) for s in (-1, 1)])
    ball('goatee', (0, -0.235, 0.0), (0.05, 0.045, 0.06), hair, head)
    ball('hat brim', (0.02, 0.0, 0.37), (0.37, 0.35, 0.045), M['team'], head, rot=(0, -0.18, 0))
    blob('hat', [((0.02, 0.03, 0.44), (0.23, 0.22, 0.12)), ((0.08, 0.05, 0.52), (0.17, 0.16, 0.07))], M['team'], head)
    ring('hat band', (0.02, 0.02, 0.41), 0.225, 0.03, M['gold'], head)
    slab('feather', [(-0.03, 0), (0.04, 0), (0.11, 0.2), (0.08, 0.42), (-0.03, 0.55), (-0.08, 0.3)], 0.03, M['cream'], head, (-0.19, 0.08, 0.42), (-0.5, -0.45, 0.3))
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('puff', [((0, 0, -0.01), (0.14, 0.14, 0.12))], M['cream'], arm)
        for k in range(4):
            a = k / 4 * math.tau
            ball('slash', (math.cos(a) * 0.1, math.sin(a) * 0.1, -0.01), (0.05, 0.05, 0.115), M['team'], arm)
        blob('sleeve', [((0, 0, -0.13), (0.075, 0.075, 0.09))], M['cloth'], arm)
        blob('fore', [((0, 0, -0.05), (0.07, 0.07, 0.09))], M['cloth'], fore)
        ball('hand', (0, 0, -0.17), (0.075, 0.075, 0.08), M['skin'], fore)
        blob('leg', [((0, 0, -0.16), (0.085, 0.09, 0.16))], hose, leg)
        blob('shoe', [((0, -0.05, -0.36), (0.09, 0.14, 0.055))], M['leather'], leg, [((0, -0.17, -0.35), (0, -1, 0.7), 0.13)])
    J['lute'] = l = pivot('lute', (-0.04, -0.33, 0.04), torso, (0.12, -0.55, 0.0))
    blob('lute body', [((-0.06, 0.02, 0), (0.21, 0.13, 0.17)), ((0.1, 0.02, 0), (0.12, 0.1, 0.1))], lute, l)
    ball('lute face', (-0.05, -0.075, 0), (0.2, 0.05, 0.155), pale, l)
    ball('rose', (0.0, -0.125, 0), (0.05, 0.015, 0.05), M['ink'], l)
    rod('neck', (0.1, -0.05, 0), (0.56, -0.05, 0), 0.034, M['wood'], l)
    rod('peg box', (0.55, -0.05, 0), (0.66, 0.05, 0), 0.042, M['team'], l)
    for z in (-0.018, 0, 0.018):
        rod('string', (-0.16, -0.125, z), (0.55, -0.092, z * 0.8), 0.006, M['white'], l)
    return J


def pose(J, action, i):
    rig.rest(J)
    strum = math.sin(i / 8 * math.tau * 2)
    if action == 'walk':
        rig.walk(J, i, stride=0.65, swing=(0, 0), bob=0.06, sway=0.1)
        rig.turn(J, 'foreR', 0.25 * strum)
        rig.turn(J, 'head', 0, 0.1 * math.sin(i / 8 * math.tau))
    else: # a great flourish
        f = [0, -0.35, -0.7, 0.55, 0.45, 0.25, 0.1, 0][i]
        rig.turn(J, 'foreR', f)
        rig.turn(J, 'armR', f * 0.5)
        rig.turn(J, 'torso', -0.22 * max(0, f) - 0.05, 0, 0.3 * f)
        rig.turn(J, 'head', 0.2 * max(0, f), 0, -0.2 * f)
        J['lute'].rotation_euler.y -= 0.35 * max(0, f)
        J['hips'].location.z += 0.05 * max(0, f)
