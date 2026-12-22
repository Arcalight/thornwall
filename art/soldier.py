"""A Soldier out of a Siege Tower: leather cap, short sword and a round shield."""
import rig
from kit import ball, blob, common, eyes, mat, ring, rod, slab

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, CARD = 8, 8, 0.75, 3.0, 0.65, 0.88, False


def build(team):
    M = common(team)
    hair = mat('hair', '#c98a3a', 0.85)
    J = rig.biped(0.36, 0.12, 0.12, (0.26, 0.26), 0.15, 0.36, arms=((-0.2, 0.3), (-0.6, -0.25)), elbows=(-0.8, -0.9))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('skirt', [((0, 0, 0.02), (0.23, 0.21, 0.13)), ((0, 0, -0.07), (0.26, 0.23, 0.08))], M['cloth'], hips)
    ring('belt', (0, 0, 0.09), 0.215, 0.042, M['leather'], hips, squash=0.9)
    blob('chest', [((0, 0, 0.12), (0.235, 0.195, 0.2)), ((0, 0, 0.23), (0.225, 0.18, 0.1))], M['leather'], torso)
    slab('tabard', [(-0.1, 0.17), (0.1, 0.17), (0.1, -0.14), (-0.1, -0.14)], 0.04, M['team'], torso, (0, -0.2, 0.12), (-0.08, 0, 0))
    ball('face', (0, -0.05, 0.17), (0.225, 0.205, 0.205), M['skin'], head)
    eyes(M, head, -0.235, 0.195, 0.088, 0.042, brow=hair)
    ball('nose', (0, -0.27, 0.13), (0.04, 0.05, 0.04), M['skin'], head)
    blob('cap', [((0, 0.03, 0.28), (0.24, 0.24, 0.16)), ((0, 0.1, 0.13), (0.215, 0.165, 0.18))], M['leather'], head)
    ring('cap rim', (0, 0.01, 0.275), 0.24, 0.034, M['team'], head)
    ball('stud', (0, 0.03, 0.44), (0.05, 0.05, 0.05), M['steel'], head)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('sleeve', [((0, 0, -0.01), (0.105, 0.105, 0.1)), ((0, 0, -0.1), (0.08, 0.08, 0.09))], M['cloth'], arm)
        blob('fore', [((0, 0, -0.05), (0.07, 0.07, 0.09)), ((0, 0, -0.15), (0.08, 0.08, 0.075))], M['skin'], fore)
        blob('boot', [((0, -0.055, -0.3), (0.095, 0.15, 0.065)), ((0, 0, -0.18), (0.088, 0.095, 0.13))], M['leather'], leg)
    f = rig.grip(J, 'R', 0.16, 0.3, -0.4)
    rod('grip', (0, 0.09, -0.16), (0, -0.09, -0.16), 0.03, M['leather'], f)
    rod('guard', (-0.1, -0.1, -0.16), (0.1, -0.1, -0.16), 0.032, M['gold'], f)
    slab('blade', [(-0.055, 0), (0.055, 0), (0.05, 0.34), (0, 0.48), (-0.05, 0.34)], 0.04, M['steel'], f, (0, -0.1, -0.16), (1.5708, 0, 0))
    ball('shield', (0.03, -0.07, -0.13), (0.2, 0.05, 0.2), M['team'], J['foreL'], rot=(1.0, 0, 0.3))
    ball('boss', (0.03, -0.12, -0.1), (0.07, 0.05, 0.07), M['gold'], J['foreL'], rot=(1.0, 0, 0.3))
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.7, swing=(0.35, 0.1), bob=0.05)
    else:
        rig.keys(J, i, rig.CHOP)
