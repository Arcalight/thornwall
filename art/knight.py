"""The Knight: steel helm with a plume, tabard, sword and shield."""
import rig
from kit import ball, blob, box, cloth, common, eyes, plate, ring, rod, slab, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.85, 3.4, 0.8, 1.15
PORTRAIT = ('strike', 1, 20)


def build(team):
    M = common(team)
    J = rig.biped(0.42, 0.17, 0.14, (0.39, 0.3), 0.19, 0.43, arms=((-0.1, 0.3), (-0.25, -0.35)), elbows=(-1.0, -0.8))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('seat', [((0, 0, 0.02), (0.3, 0.26, 0.17))], M['steel'], hips)
    cloth('skirt', (0, -0.27, 0.06), 0.36, 0.33, M['cloth'], M['gold'], hips, lean=-0.14)
    cloth('skirt back', (0, 0.27, 0.06), 0.4, 0.33, M['cloth'], M['gold'], hips, lean=0.14)
    ring('belt', (0, 0, 0.08), 0.3, 0.055, M['leather'], hips, squash=0.88)
    box('buckle', (0, -0.31, 0.08), (0.075, 0.03, 0.06), M['gold'], hips, bevel=0.02)
    blob('chest', [((0, 0, 0.18), (0.35, 0.28, 0.27)), ((0, 0, 0.3), (0.32, 0.26, 0.14))], M['team'], torso)
    ring('collar', (0, 0, 0.4), 0.21, 0.05, M['gold'], torso, squash=0.9)
    slab('crest', [(0, 0.1), (0.09, 0.02), (0.06, -0.09), (0, -0.13), (-0.06, -0.09), (-0.09, 0.02)], 0.05, M['gold'], torso, (0, -0.285, 0.21), (-0.1, 0, 0))
    # helm
    blob('helm', [((0, 0, 0.27), (0.35, 0.35, 0.33)), ((0, 0, 0.12), (0.335, 0.335, 0.2))], M['steel'], head)
    ball('visor hole', (0, -0.21, 0.22), (0.265, 0.17, 0.1), M['ink'], head)
    ball('face', (0, -0.225, 0.215), (0.235, 0.15, 0.082), M['skin'], head)
    eyes(M, head, -0.375, 0.225, 0.095, 0.042)
    ring('brow band', (0, 0, 0.345), 0.335, 0.038, M['gold'], head)
    rod('nose guard', (0, -0.36, 0.38), (0, -0.405, 0.15), 0.038, M['gold'], head, 0.026)
    for s in (-1, 1):
        ball('cheek plate', (s * 0.2, -0.265, 0.1), (0.13, 0.085, 0.09), M['steel'], head)
        ball('rivet', (s * 0.34, 0, 0.345), (0.05, 0.05, 0.05), M['gold'], head)
    blob('plume', [((0, -0.1, 0.64), (0.07, 0.13, 0.11)), ((0, 0.06, 0.7), (0.085, 0.16, 0.13)), ((0, 0.24, 0.62), (0.08, 0.15, 0.15)), ((0, 0.36, 0.45), (0.065, 0.1, 0.17))], M['cloth'], head)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        plate('pauldron', (s * 0.02, 0, 0.0), (0.185, 0.185, 0.17), M['steel'], arm, low=-0.05)
        ring('pauldron trim', (s * 0.02, 0, -0.04), 0.18, 0.026, M['gold'], arm)
        blob('sleeve', [((0, 0, -0.1), (0.11, 0.11, 0.14))], M['cloth'], arm)
        blob('gauntlet', [((0, 0, -0.06), (0.105, 0.105, 0.11)), ((0, 0, -0.19), (0.12, 0.12, 0.11))], M['steel'], fore)
        ring('cuff', (0, 0, -0.08), 0.105, 0.03, M['gold'], fore)
        blob('leg', [((0, 0, -0.1), (0.135, 0.14, 0.16)), ((0, -0.05, -0.33), (0.145, 0.19, 0.09)), ((0, 0, -0.24), (0.125, 0.13, 0.12))], M['steel'], leg)
        ball('knee', (0, -0.12, -0.13), (0.075, 0.05, 0.075), M['gold'], leg)
    # sword: the blade points away from the fist, along -Y of the forearm
    f = rig.grip(J, 'R', 0.2, 0.35, -0.45)
    rod('grip', (0, 0.12, -0.2), (0, -0.16, -0.2), 0.04, M['leather'], f)
    ball('pommel', (0, 0.15, -0.2), (0.06, 0.06, 0.06), M['gold'], f)
    rod('guard', (-0.17, -0.17, -0.2), (0.17, -0.17, -0.2), 0.045, M['gold'], f)
    slab('blade', [(-0.085, 0), (0.085, 0), (0.085, 0.68), (0, 0.86), (-0.085, 0.68)], 0.05, M['steel'], f, (0, -0.17, -0.2), (1.5708, 0, 0))
    # shield, on the outside of the forearm
    g = J['foreL']
    ball('shield rim', (0.12, -0.1, -0.16), (0.06, 0.33, 0.33), M['gold'], g)
    ball('shield', (0.145, -0.1, -0.16), (0.07, 0.275, 0.275), M['team'], g)
    ball('boss', (0.215, -0.1, -0.16), (0.05, 0.1, 0.1), M['gold'], g)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, swing=(0.25, 0.2))
    else:
        rig.keys(J, i, rig.CHOP)
