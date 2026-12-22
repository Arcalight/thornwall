"""One of the Archers: hood, long braid, quiver and bow."""
import math
import rig
from kit import ball, blob, common, eyes, mat, ring, rod, slab, tube, cloth, pivot

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.75, 2.7, 0.65, 1.15
PORTRAIT = ('strike', 1, 25)


def bow(M, hand, size=0.44):
    pts = [(0, -0.02 + 0.2 * math.cos(t) - 0.2, size * math.sin(t) / math.sin(1.25)) for t in (k / 8 * 2.5 - 1.25 for k in range(9))]
    pts = [(x, -y - 0.12, z) for x, y, z in pts]
    pts = [(x, -0.16 - 0.24 * (math.cos(k / 8 * math.pi - math.pi / 2)) + 0.2, z) for k, (x, y, z) in enumerate(pts)]
    tube('bow', pts, 0.036, M['wood'], hand)
    for z in (pts[0], pts[-1]):
        ball('tip', z, (0.03, 0.03, 0.03), M['gold'], hand)
    rod('string', pts[0], pts[-1], 0.009, M['cream'], hand)


def build(team):
    M = common(team)
    hair = mat('hair', '#e2762b', 0.6)
    J = rig.biped(0.36, 0.11, 0.1, (0.23, 0.25), 0.17, 0.33, arms=((-0.95, 0.35), (-1.35, -0.15)), elbows=(-1.05, -0.12))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('tunic', [((0, 0, 0.02), (0.22, 0.19, 0.14)), ((0, 0, -0.08), (0.25, 0.22, 0.09))], M['cloth'], hips)
    ring('belt', (0, 0, 0.08), 0.2, 0.036, M['leather'], hips, squash=0.88)
    ball('buckle', (0, -0.21, 0.08), (0.04, 0.025, 0.04), M['gold'], hips)
    blob('chest', [((0, 0, 0.12), (0.22, 0.18, 0.2)), ((0, 0, 0.23), (0.21, 0.17, 0.1))], M['cloth'], torso)
    ring('scarf', (0, 0, 0.31), 0.145, 0.065, M['deep'], torso)
    rod('strap', (-0.17, -0.12, 0.28), (0.17, -0.14, 0.02), 0.028, M['leather'], torso)
    # head in a hood
    ball('face', (0, -0.05, 0.22), (0.255, 0.24, 0.235), M['skin'], head)
    eyes(M, head, -0.265, 0.21, 0.1, 0.043, brow=hair)
    ball('nose', (0, -0.295, 0.15), (0.03, 0.03, 0.025), M['skin'], head)
    blob('fringe', [((-0.1, -0.22, 0.37), (0.15, 0.08, 0.07)), ((0.09, -0.23, 0.38), (0.14, 0.07, 0.06))], hair, head)
    blob('hood', [((0, 0.05, 0.29), (0.305, 0.27, 0.27)), ((0, 0.12, 0.16), (0.28, 0.2, 0.22)), ((0, 0.24, 0.42), (0.1, 0.15, 0.1)), ((0, 0.36, 0.38), (0.055, 0.1, 0.06))], M['deep'], head)
    blob('braid', [((0.2, -0.12, 0.08), (0.055, 0.055, 0.08)), ((0.215, -0.15, -0.02), (0.05, 0.05, 0.07)), ((0.21, -0.17, -0.12), (0.04, 0.04, 0.06))], hair, head)
    ball('tie', (0.21, -0.17, -0.09), (0.05, 0.05, 0.022), M['gold'], head)
    # quiver
    rod('quiver', (0.1, 0.2, 0.0), (-0.12, 0.23, 0.34), 0.075, M['leather'], torso, 0.09)
    for x, y in ((-0.13, 0.25), (-0.17, 0.2), (-0.09, 0.21)):
        rod('shaft', (x, y, 0.32), (x - 0.06, y + 0.01, 0.45), 0.014, M['wood'], torso)
        ball('fletching', (x - 0.06, y + 0.01, 0.46), (0.035, 0.035, 0.05), M['cream'], torso)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('sleeve', [((0, 0, -0.03), (0.095, 0.095, 0.09)), ((0, 0, -0.12), (0.075, 0.075, 0.1))], M['cloth'], arm)
        blob('forearm', [((0, 0, -0.05), (0.065, 0.065, 0.09)), ((0, 0, -0.17), (0.07, 0.07, 0.07))], M['skin'], fore)
        rod('bracer', (0, 0, -0.02), (0, 0, -0.12), 0.075, M['leather'], fore)
        blob('leg', [((0, 0, -0.1), (0.085, 0.09, 0.14))], M['cream'], leg)
        blob('boot', [((0, 0, -0.22), (0.095, 0.1, 0.1)), ((0, -0.05, -0.3), (0.1, 0.145, 0.065))], M['leather'], leg)
    J['bow'] = pivot('bow', (0, 0, -0.2), J['foreL'], (1.47, 0, 0))
    bow(M, J['bow'])
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, swing=(0.2, 0.12), bob=0.04)
    else:
        rig.keys(J, i, rig.SHOOT)
