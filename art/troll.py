"""The Troll: a mossy hulk of a bridge keeper with long arms, tusks and a club made from a tree."""
import rig
from kit import ball, blob, cloth, common, eyes, mat, plate, ring, rod, spike, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 1.15, 4.6, 1.05, 1.12
PORTRAIT = ('strike', 1, 20)


def build(team):
    M = common(team)
    hide, belly, moss = mat('hide', '#6f9a86', 0.8, mottle=0.18), mat('belly', '#a9c4a4', 0.8), mat('moss', '#6fae35', 0.9, mottle=0.25)
    bark, tusk = mat('bark', '#6d4527', 0.85, mottle=0.25), mat('tusk', '#fff3d6', 0.35)
    J = rig.biped(0.46, 0.27, 0.16, (0.62, 0.42), 0.36, 0.52, arms=((-0.15, 0.3), (0.0, -0.32)), elbows=(-0.7, -0.45))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('seat', [((0, 0.02, 0.02), (0.42, 0.36, 0.26))], hide, hips)
    cloth('loincloth', (0, -0.37, 0.08), 0.48, 0.38, M['cloth'], M['gold'], hips, lean=-0.12)
    cloth('loincloth back', (0, 0.36, 0.08), 0.5, 0.38, M['cloth'], M['gold'], hips, lean=0.12)
    ring('belt', (0, 0, 0.12), 0.42, 0.07, M['leather'], hips, squash=0.88)
    ball('buckle', (0, -0.42, 0.12), (0.12, 0.05, 0.1), M['gold'], hips)
    blob('trunk', [((0, 0.02, 0.2), (0.5, 0.42, 0.36)), ((0, 0.1, 0.46), (0.58, 0.42, 0.3))], hide, torso)
    blob('paunch', [((0, -0.2, 0.18), (0.34, 0.26, 0.27))], belly, torso)
    blob('mossy back', [((-0.2, 0.32, 0.6), (0.32, 0.2, 0.17)), ((0.22, 0.32, 0.55), (0.3, 0.2, 0.2)), ((0, 0.4, 0.38), (0.32, 0.12, 0.24))], moss, torso,
         [((x, 0.38, z), (x, 1, 0.3), 0.2) for x, z in ((-0.35, 0.55), (-0.1, 0.68), (0.18, 0.66), (0.38, 0.5), (0, 0.3))])
    for x, z, s in ((-0.28, 0.76, 0.1), (0.3, 0.75, 0.08), (-0.12, 0.82, 0.07)): # toadstools on his back
        rod('stalk', (x, 0.33, z - 0.08), (x, 0.36, z + s), 0.035, M['cream'], torso)
        ball('toadstool', (x, 0.36, z + s), (s * 1.1, s * 1.1, s * 0.65), M['team'], torso)
    blob('skull', [((0, -0.1, 0.14), (0.31, 0.29, 0.26)), ((0, -0.22, 0.02), (0.29, 0.22, 0.17))], hide, head)
    blob('jaw', [((0, -0.3, -0.05), (0.25, 0.16, 0.1))], belly, head)
    eyes(M, head, -0.36, 0.17, 0.12, 0.05, brow=moss)
    blob('nose', [((0, -0.43, 0.08), (0.085, 0.13, 0.1)), ((0, -0.5, 0.02), (0.1, 0.08, 0.08))], hide, head)
    blob('hair', [((0, 0.02, 0.33), (0.2, 0.22, 0.1))], moss, head, [((x, 0.0, 0.36), (x * 2, 0.35, 1), 0.24) for x in (-0.14, 0, 0.14)])
    for s, side in ((-1, 'R'), (1, 'L')):
        spike('tusk', (s * 0.15, -0.42, -0.03), (s * 0.25, -0.35, 1), 0.05, 0.22, tusk, head)
        blob('ear', [((s * 0.33, 0, 0.13), (0.12, 0.05, 0.09))], hide, head, [((s * 0.4, 0, 0.15), (s, 0.2, 0.3), 0.24)])
        ring('earring', (s * 0.4, -0.03, 0.05), 0.05, 0.016, M['gold'], head, tilt=1.57)
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('arm', [((0, 0, 0), (0.2, 0.2, 0.19)), ((0, 0, -0.2), (0.155, 0.155, 0.22))], hide, arm)
        blob('fore', [((0, 0, -0.08), (0.16, 0.16, 0.17)), ((0, 0, -0.27), (0.19, 0.19, 0.17))], hide, fore)
        ring('wristband', (0, 0, -0.12), 0.165, 0.05, M['leather'], fore)
        for k in (-1, 0, 1):
            ball('knuckle', (k * 0.09, -0.12, -0.37), (0.065, 0.08, 0.07), hide, fore)
        blob('leg', [((0, 0, -0.12), (0.19, 0.2, 0.2)), ((0, -0.08, -0.36), (0.21, 0.27, 0.1))], hide, leg)
        for k in (-1, 0, 1):
            ball('toenail', (k * 0.11, -0.33, -0.36), (0.05, 0.05, 0.045), tusk, leg)
    plate('pauldron', (0.03, 0, 0.05), (0.27, 0.27, 0.24), M['team'], J['armL'], low=-0.03)
    ring('pauldron trim', (0.03, 0, 0.02), 0.265, 0.035, M['gold'], J['armL'])
    spike('stud', (0.08, 0, 0.24), (0.3, 0, 1), 0.07, 0.17, M['gold'], J['armL'])
    f = rig.grip(J, 'R', 0.29, 0.3, -0.4)
    rod('club', (0, 0.32, -0.29), (0, -0.55, -0.29), 0.075, bark, f, 0.13)
    blob('club head', [((0, -0.72, -0.29), (0.2, 0.3, 0.2)), ((0.04, -0.92, -0.27), (0.18, 0.18, 0.18))], bark, f)
    for x, y, z in ((0.2, -0.7, -0.24), (-0.2, -0.82, -0.3), (0.02, -0.75, -0.08), (0.05, -0.95, -0.46), (0.03, -1.1, -0.25)):
        spike('stub', (x * 0.75, y, -0.29 + (z + 0.29) * 0.75), (x * 2, -0.2 if y > -1 else -1, (z + 0.29) * 2), 0.06, 0.16, M['steel'], f)
    ring('band', (0, -0.52, -0.29), 0.14, 0.035, M['gold'], f, tilt=1.57)
    ball('leaf', (0.12, -0.45, -0.18), (0.12, 0.05, 0.08), moss, f)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.5, swing=(0.3, 0.4), bob=0.06, sway=0.1, lift=0.08)
    else:
        rig.keys(J, i, rig.CHOP)
