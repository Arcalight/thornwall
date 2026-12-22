"""The Pikemen: kettle helms, padded coats and very long pikes."""
import rig
from kit import ball, blob, cloth, common, eyes, mat, ring, rod, slab

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.8, 4.4, 0.75, 1.02
PORTRAIT = ('strike', 0, 38)


def build(team):
    M = common(team)
    pad, hair = mat('padding', '#e9dcc0', 0.9), mat('moustache', '#a2592a', 0.8)
    J = rig.biped(0.4, 0.14, 0.13, (0.31, 0.28), 0.17, 0.4, arms=((-0.35, 0.3), (-0.95, -0.12)), elbows=(-1.0, -0.55))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('skirt', [((0, 0, 0.04), (0.27, 0.24, 0.13)), ((0, 0, -0.08), (0.3, 0.27, 0.1))], pad, hips)
    ring('hem', (0, 0, -0.15), 0.285, 0.035, M['cloth'], hips, squash=0.9)
    ring('belt', (0, 0, 0.1), 0.255, 0.045, M['leather'], hips, squash=0.88)
    ball('buckle', (0, -0.25, 0.1), (0.065, 0.03, 0.055), M['gold'], hips)
    blob('chest', [((0, 0, 0.14), (0.28, 0.23, 0.22)), ((0, 0, 0.25), (0.27, 0.21, 0.12))], M['cloth'], torso)
    slab('stripe', [(-0.07, 0.2), (0.07, 0.2), (0.07, -0.13), (-0.07, -0.13)], 0.04, M['light'], torso, (0, -0.225, 0.14), (-0.08, 0, 0))
    blob('gorget', [((0, 0, 0.33), (0.21, 0.19, 0.075))], M['steel'], torso)
    ball('face', (0, -0.05, 0.17), (0.235, 0.215, 0.215), M['skin'], head)
    eyes(M, head, -0.245, 0.2, 0.09, 0.041, brow=hair)
    ball('nose', (0, -0.285, 0.135), (0.05, 0.06, 0.045), M['skin'], head)
    blob('moustache', [((s * 0.075, -0.26, 0.075), (0.09, 0.05, 0.04)) for s in (-1, 1)], hair, head)
    blob('hair', [((0, 0.08, 0.13), (0.23, 0.17, 0.17))], hair, head)
    ball('kettle brim', (0, -0.01, 0.31), (0.38, 0.38, 0.06), M['steel'], head)
    blob('kettle', [((0, 0, 0.35), (0.25, 0.25, 0.17)), ((0, 0, 0.47), (0.1, 0.13, 0.07))], M['steel'], head)
    ring('kettle band', (0, 0, 0.345), 0.25, 0.03, M['team'], head)
    slab('feather', [(-0.04, 0), (0.04, 0), (0.09, 0.2), (0.03, 0.36), (-0.05, 0.24)], 0.03, M['team'], head, (0.2, 0.08, 0.37), (-0.5, 0.35, 0.4))
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('puff', [((0, 0, 0), (0.135, 0.135, 0.125)), ((0, 0, -0.1), (0.1, 0.1, 0.11))], pad, arm)
        ring('puff band', (0, 0, -0.05), 0.125, 0.024, M['cloth'], arm)
        blob('fore', [((0, 0, -0.06), (0.09, 0.09, 0.1))], pad, fore)
        blob('glove', [((0, 0, -0.17), (0.09, 0.09, 0.085))], M['leather'], fore)
        blob('leg', [((0, 0, -0.12), (0.105, 0.11, 0.14))], M['cloth'], leg)
        blob('boot', [((0, -0.06, -0.33), (0.105, 0.165, 0.07)), ((0, 0, -0.24), (0.1, 0.11, 0.1))], M['leather'], leg)
    # the pike rides on the chest, held in both hands, and slides forward when it strikes
    J['pike'] = p = rig.pivot('pike', (-0.2, -0.3, 0.02), torso, (0.12, 0, 0.16))
    rod('shaft', (0, 0.85, 0), (0, -1.3, 0), 0.035, M['wood'], p)
    ring('socket', (0, -1.28, 0), 0.05, 0.022, M['gold'], p, tilt=1.57)
    slab('head', [(-0.035, 0), (0.035, 0), (0.095, 0.1), (0, 0.42), (-0.095, 0.1)], 0.045, M['steel'], p, (0, -1.28, 0), (1.5708, 0, 0))
    cloth('pennant', (0, -1.08, -0.02), 0.16, 0.24, M['cloth'], M['gold'], p)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.55, swing=(0.05, 0.05))
        return
    push = [0, -0.16, -0.3, 0.55, 0.5, 0.3, 0.14, 0.04][i]
    lean = [0, -0.05, -0.1, 0.3, 0.28, 0.17, 0.08, 0.02][i]
    J['pike'].location.y -= push
    rig.turn(J, 'torso', lean, 0, push * 0.35)
    rig.turn(J, 'head', -lean * 0.6, 0, -push * 0.3)
    rig.turn(J, 'armR', -push * 1.2)
    rig.turn(J, 'foreR', push * 0.9)
    rig.turn(J, 'armL', -push * 0.5)
    rig.turn(J, 'foreL', push * 0.7)
    rig.turn(J, 'legL', -max(0, push) * 0.9)
    rig.turn(J, 'legR', max(0, push) * 0.8)
