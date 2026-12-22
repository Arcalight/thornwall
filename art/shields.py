"""The Shieldbearers: stocky, helmed, and mostly hidden behind a tall shield."""
import rig
from kit import ball, blob, box, common, eyes, mat, pivot, ring, rod, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.7, 3.4, 0.7, 1.0
PORTRAIT = ('walk', 0, 28)


def build(team):
    M = common(team)
    beard, mail = mat('beard', '#8a5a34', 0.85, mottle=0.2), mat('mail', '#8f97ad', 0.45, 0.4)
    J = rig.biped(0.34, 0.15, 0.13, (0.31, 0.27), 0.15, 0.37, arms=((-0.3, 0.35), (-1.0, 0.1)), elbows=(-0.8, -0.5))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('skirt', [((0, 0, 0.03), (0.29, 0.26, 0.14)), ((0, 0, -0.09), (0.31, 0.28, 0.09))], mail, hips)
    ring('belt', (0, 0, 0.1), 0.275, 0.05, M['leather'], hips, squash=0.9)
    blob('chest', [((0, 0, 0.13), (0.31, 0.26, 0.22)), ((0, 0, 0.24), (0.3, 0.24, 0.12))], M['cloth'], torso)
    blob('collar', [((0, 0, 0.33), (0.23, 0.21, 0.07))], mail, torso)
    ball('face', (0, -0.05, 0.16), (0.23, 0.21, 0.2), M['skin'], head)
    eyes(M, head, -0.24, 0.2, 0.09, 0.042, brow=beard)
    ball('nose', (0, -0.28, 0.13), (0.055, 0.065, 0.05), M['skin'], head)
    blob('beard', [((0, -0.17, 0.02), (0.2, 0.12, 0.11)), ((0, -0.2, -0.07), (0.13, 0.08, 0.1))], beard, head)
    blob('helm', [((0, 0.03, 0.27), (0.265, 0.265, 0.19)), ((0, 0.1, 0.14), (0.24, 0.19, 0.19))], M['steel'], head)
    ring('helm rim', (0, 0.01, 0.27), 0.262, 0.036, M['gold'], head)
    box('nose guard', (0, -0.262, 0.2), (0.028, 0.02, 0.1), M['steel'], head, bevel=0.01)
    spike('helm point', (0, 0.03, 0.43), (0, 0, 1), 0.06, 0.18, M['gold'], head)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        ball('shoulder', (s * 0.02, 0, 0.02), (0.15, 0.15, 0.13), M['steel'], arm)
        blob('arm', [((0, 0, -0.08), (0.09, 0.09, 0.12))], mail, arm)
        blob('fore', [((0, 0, -0.05), (0.085, 0.085, 0.1)), ((0, 0, -0.16), (0.095, 0.095, 0.085))], M['leather'], fore)
        blob('boot', [((0, -0.06, -0.28), (0.115, 0.17, 0.07)), ((0, 0, -0.16), (0.11, 0.12, 0.13))], M['leather'], leg)
    f = rig.grip(J, 'R', 0.18, 0.2, -0.4)
    rod('haft', (0, 0.14, -0.18), (0, -0.4, -0.18), 0.034, M['wood'], f)
    for s in (-1, 1): # a stubby two-sided axe
        slab('axe', [(0, 0.05), (s * 0.2, 0.15), (s * 0.24, 0), (s * 0.2, -0.15), (0, -0.05)], 0.05, M['steel'], f, (0, -0.36, -0.18), (1.5708, 0, 0))
    # the shield rides on the body, not the arm, so it always faces the enemy
    J['shield'] = h = pivot('shield', (0.1, -0.42, 0.1), torso, (-0.06, 0, 0))
    edge = [(-0.3, 0.42), (0, 0.5), (0.3, 0.42), (0.32, -0.2), (0.17, -0.46), (0, -0.54), (-0.17, -0.46), (-0.32, -0.2)]
    slab('rim', edge, 0.07, M['gold'], h, bevel=0.03)
    slab('board', [(x * 0.86, z * 0.88) for x, z in edge], 0.11, M['team'], h, bevel=0.03)
    slab('stripe', [(-0.055, 0.42), (0.055, 0.42), (0.055, -0.45), (-0.055, -0.45)], 0.13, M['light'], h)
    slab('bar', [(-0.26, 0.09), (0.26, 0.09), (0.26, -0.02), (-0.26, -0.02)], 0.13, M['light'], h)
    ball('boss', (0, -0.07, 0.035), (0.12, 0.07, 0.12), M['steel'], h)
    for x, z in ((-0.2, 0.33), (0.2, 0.33), (-0.22, -0.2), (0.22, -0.2)):
        ball('rivet', (x, -0.06, z), (0.03, 0.02, 0.03), M['gold'], h)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.55, swing=(0.25, 0.0), bob=0.035, sway=0.08)
    else:
        rig.keys(J, i, {k: v for k, v in rig.CHOP.items() if k != 'armL'})
        J['shield'].location.x += [0, 0.05, 0.12, 0.2, 0.2, 0.12, 0.05, 0][i]
        J['shield'].rotation_euler.z += [0, 0.1, 0.25, 0.1, 0.05, 0, 0, 0][i]
