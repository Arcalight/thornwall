"""A Skeleton raised by the Necromancer: big skull, few bones, rusty sword."""
import rig
from kit import ball, blob, cloth, common, mat, ring, rod, slab

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, CARD = 8, 8, 0.75, 3.0, 0.65, 0.82, False


def build(team):
    M = common(team)
    bone, rust = mat('bone', '#f4ecd8', 0.6), mat('old iron', '#8b8f9c', 0.5, 0.4)
    glow = mat('eye light', '#7dffb0', 0.3, glow=1.8)
    J = rig.biped(0.4, 0.12, 0.13, (0.25, 0.27), 0.18, 0.37, arms=((-0.2, 0.25), (-0.1, -0.3)), elbows=(-0.9, -0.6))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('pelvis', [((s * 0.08, 0, 0), (0.11, 0.09, 0.08)) for s in (-1, 1)], bone, hips)
    cloth('rag', (0, -0.1, 0.02), 0.26, 0.26, M['cloth'], M['deep'], hips, lean=-0.1)
    cloth('rag back', (0, 0.1, 0.02), 0.26, 0.26, M['cloth'], M['deep'], hips, lean=0.1)
    rod('spine', (0, 0.03, -0.12), (0, 0.03, 0.34), 0.045, bone, torso)
    for z, r in ((0.06, 0.13), (0.15, 0.17), (0.24, 0.18)):
        ring('rib', (0, 0, z), r, 0.03, bone, torso, squash=0.75)
    rod('collarbone', (-0.24, 0, 0.29), (0.24, 0, 0.29), 0.04, bone, torso)
    blob('skull', [((0, 0, 0.2), (0.27, 0.27, 0.24)), ((0, -0.1, 0.06), (0.18, 0.16, 0.11))], bone, head)
    for s, side in ((-1, 'R'), (1, 'L')):
        ball('socket', (s * 0.1, -0.225, 0.19), (0.085, 0.06, 0.09), M['ink'], head)
        ball('light', (s * 0.1, -0.275, 0.185), (0.036, 0.025, 0.04), glow, head)
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        ball('shoulder', (0, 0, 0), (0.07,) * 3, bone, arm)
        rod('upper', (0, 0, 0), (0, 0, -0.18), 0.036, bone, arm)
        ball('elbow', (0, 0, 0), (0.055,) * 3, bone, fore)
        rod('lower', (0, 0, 0), (0, 0, -0.17), 0.034, bone, fore)
        ball('fist', (0, 0, -0.2), (0.07, 0.07, 0.065), bone, fore)
        rod('thigh', (0, 0, 0), (0, 0, -0.18), 0.045, bone, leg)
        ball('knee', (0, -0.01, -0.18), (0.06,) * 3, bone, leg)
        rod('shin', (0, 0, -0.18), (0, 0, -0.35), 0.04, bone, leg)
        ball('foot', (0, -0.06, -0.365), (0.075, 0.13, 0.045), bone, leg)
    ball('nose hole', (0, -0.262, 0.1), (0.03, 0.02, 0.04), M['ink'], head)
    for x in (-0.09, -0.045, 0, 0.045, 0.09):
        ball('tooth', (x, -0.25 + abs(x) * 0.4, 0.0), (0.02, 0.018, 0.03), M['white'], head)
    ball('cap', (0, 0.02, 0.34), (0.25, 0.25, 0.12), rust, head)
    ring('cap rim', (0, 0.02, 0.31), 0.255, 0.035, M['team'], head)
    f = rig.grip(J, 'R', 0.2, 0.3, -0.4)
    rod('grip', (0, 0.1, -0.2), (0, -0.12, -0.2), 0.032, M['leather'], f)
    rod('guard', (-0.12, -0.13, -0.2), (0.12, -0.13, -0.2), 0.034, M['gold'], f)
    slab('blade', [(-0.06, 0), (0.06, 0), (0.07, 0.2), (0.05, 0.28), (0.07, 0.42), (0, 0.58), (-0.06, 0.42)], 0.04, rust, f, (0, -0.13, -0.2), (1.5708, 0, 0))
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.7, bob=0.06, sway=0.12)
    else:
        rig.keys(J, i, rig.CHOP)
