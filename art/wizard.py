"""The Wizard: robe, great beard, bent hat and a staff that burns at the tip."""
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, spike, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.7, 3.5, 0.9, 1.1
PORTRAIT = ('strike', 1, 22)


def build(team):
    M = common(team)
    beard, fire, core = mat('beard', '#f4f1fb', 0.8), mat('fire', '#ff7a1a', 0.5, glow=0.9), mat('core', '#ffe27a', 0.4, glow=1.4)
    J = rig.biped(0.36, 0.12, 0.2, (0.29, 0.26), 0.18, 0.38, arms=((-0.35, 0.3), (-0.2, -0.3)), elbows=(-0.9, -0.7))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('robe', [((0, 0, z), (0.36 - 0.24 * (z + 0.17), 0.33 - 0.22 * (z + 0.17), 0.12)) for z in (-0.17, -0.1, -0.03, 0.04, 0.11, 0.18)], M['cloth'], hips)
    ring('hem', (0, 0, -0.22), 0.34, 0.04, M['gold'], hips, squash=0.92)
    ring('sash', (0, 0, 0.16), 0.275, 0.05, M['gold'], hips, squash=0.88)
    blob('chest', [((0, 0, 0.1), (0.28, 0.23, 0.22)), ((0, 0, 0.24), (0.27, 0.21, 0.11))], M['cloth'], torso)
    blob('mantle', [((0, 0.02, 0.26), (0.34, 0.26, 0.1))], M['deep'], torso)
    ball('face', (0, -0.05, 0.2), (0.25, 0.23, 0.22), M['skin'], head)
    eyes(M, head, -0.255, 0.22, 0.1, 0.043, brow=beard)
    ball('nose', (0, -0.3, 0.14), (0.055, 0.065, 0.05), M['skin'], head)
    blob('beard', [((0, -0.2, 0.05), (0.22, 0.12, 0.1)), ((0, -0.24, -0.1), (0.17, 0.09, 0.15)), ((0, -0.25, -0.26), (0.09, 0.06, 0.13)), ((-0.1, -0.28, 0.1), (0.1, 0.05, 0.045)), ((0.1, -0.28, 0.1), (0.1, 0.05, 0.045)),
                   ((-0.21, -0.04, 0.12), (0.07, 0.13, 0.14)), ((0.21, -0.04, 0.12), (0.07, 0.13, 0.14))], beard, head)
    blob('hair', [((0, 0.1, 0.12), (0.24, 0.16, 0.2))], beard, head)
    J['hat'] = h = pivot('hat', (0, 0.05, 0.36), head, (-0.3, 0, 0))
    ball('brim', (0, 0, 0), (0.4, 0.4, 0.045), M['deep'], h)
    blob('crown', [((0, 0, 0.05), (0.27, 0.26, 0.1)), ((0, 0.01, 0.19), (0.2, 0.19, 0.13)), ((0.01, 0.05, 0.34), (0.135, 0.13, 0.13)), ((0.04, 0.12, 0.46), (0.085, 0.09, 0.1)), ((0.1, 0.21, 0.5), (0.05, 0.08, 0.05))], M['deep'], h)
    ring('hatband', (0, 0, 0.055), 0.27, 0.036, M['gold'], h)
    ball('star', (0, -0.275, 0.09), (0.07, 0.03, 0.07), M['light'], h)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('sleeve', [((0, 0, -0.03), (0.115, 0.115, 0.1)), ((0, 0, -0.14), (0.1, 0.1, 0.1))], M['cloth'], arm)
        blob('cuff', [((0, 0, -0.03), (0.1, 0.1, 0.08)), ((0, 0.02, -0.12), (0.13, 0.15, 0.07))], M['cloth'], fore)
        ring('cuff trim', (0, 0.02, -0.15), 0.12, 0.025, M['gold'], fore)
        ball('hand', (0, 0, -0.21), (0.078, 0.078, 0.08), M['skin'], fore)
        blob('boot', [((0, -0.06, -0.31), (0.1, 0.16, 0.06)), ((0, 0, -0.2), (0.09, 0.1, 0.12))], M['leather'], leg)
    f = rig.grip(J, 'R', 0.21, -0.1, -0.35)
    tube('staff', [(0, 0.52, -0.05), (0, 0.2, -0.17), (0, -0.2, -0.22), (0, -0.62, -0.23)], 0.05, M['wood'], f)
    for x, z in ((0.1, 0), (-0.1, 0), (0, 0.1), (0, -0.1)):
        spike('prong', (0, -0.58, -0.23), (x * 5, -1, z * 5), 0.032, 0.2, M['wood'], f)
    ball('flame', (0, -0.76, -0.23), (0.135, 0.15, 0.135), fire, f)
    ball('flame core', (0, -0.77, -0.17), (0.09, 0.1, 0.1), core, f)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.45, swing=(0.12, 0.35), sway=0.05)
    else:
        rig.keys(J, i, rig.CAST)
