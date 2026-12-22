"""The Bear, modelled and animated in Blender. One unit is one tile; it faces -Y, towards the camera."""
import math
from kit import blob, ball, spike, box, ring, plate, cloth, pivot, mat

FUR, FUR_DARK, PALE = '#a05c28', '#552b14', '#f2c088'
GOLD, STEEL, LEATHER, INK = '#ffb71e', '#c4cfe2', '#5a3018', '#1c1016'


def build(team):
    """Returns the joints that `pose` moves."""
    fur, pale, dark = mat('fur', FUR, 0.85, mottle=0.28), mat('pale', PALE, 0.8), mat('dark', FUR_DARK, 0.85)
    gold, steel, leather = mat('gold', GOLD, 0.28, 0.55), mat('steel', STEEL, 0.3, 0.5), mat('leather', LEATHER, 0.6)
    ink, shine = mat('ink', INK, 0.15), mat('shine', '#ffffff', 0.2, glow=1.0)
    blue, deep = mat('team', team['main'], 0.38, 0.15), mat('deep', team['dark'], 0.7)
    claw, tooth = mat('claw', '#f3e6c8', 0.35), mat('tooth', '#fffaf0', 0.3)
    J = {}
    root = J['root'] = pivot('root', (0, 0, 0))
    hips = J['hips'] = pivot('hips', (0, 0, 0.62), root)

    # belly and hips
    blob('belly', [((0, -0.03, 0.12), (0.56, 0.49, 0.46)), ((0, 0.02, -0.1), (0.5, 0.45, 0.32))], fur, hips)
    ball('tail', (0, 0.5, 0.0), (0.14, 0.14, 0.14), dark, hips)
    ring('belt', (0, -0.02, 0.05), 0.535, 0.095, leather, hips, squash=0.9, height=1.25)
    box('buckle', (0, -0.55, 0.05), (0.17, 0.05, 0.14), gold, hips, bevel=0.05)
    box('buckle in', (0, -0.59, 0.05), (0.085, 0.03, 0.065), leather, hips, bevel=0.02)
    cloth('apron', (0, -0.545, -0.06), 0.46, 0.42, blue, gold, hips, lean=-0.12)
    cloth('tailcoat', (0, 0.51, -0.04), 0.62, 0.44, blue, gold, hips, lean=0.16)

    # chest, tilted by the torso joint
    torso = J['torso'] = pivot('torso', (0, 0, 0.24), hips)
    tufts = [((x, -0.28 - 0.1 * (1 - abs(x) * 2), 0.64), (x * 0.5, -1, -0.35), 0.17) for x in (-0.3, -0.15, 0, 0.15, 0.3)]
    mane = [((x, 0.4 - abs(x) * 0.35, z), (x * 0.9, 1, -0.75), 0.3) for z, xs in ((0.78, (-0.2, 0.0, 0.2)), (0.6, (-0.36, -0.12, 0.12, 0.36))) for x in xs]
    blob('chest', [((0, 0.02, 0.3), (0.63, 0.5, 0.48)), ((0, 0.12, 0.58), (0.56, 0.42, 0.33))], fur, torso, tufts + mane)
    plate('breastplate', (0, -0.015, 0.27), (0.68, 0.555, 0.46), blue, torso)
    ring('collar trim', (0, 0.0, 0.5), 0.575, 0.045, gold, torso, squash=0.85)
    ring('waist trim', (0, -0.01, 0.03), 0.575, 0.045, gold, torso, squash=0.85)
    ball('emblem', (0, -0.565, 0.26), (0.175, 0.055, 0.175), gold, torso)
    ball('emblem gem', (0, -0.605, 0.26), (0.1, 0.045, 0.1), mat('gem', team['light'], 0.12, glow=0.25), torso)

    # head
    head = J['head'] = pivot('head', (0, -0.16, 0.78), torso)
    cheeks = [((s * 0.4, -0.06, z), (s, -0.1, -0.55), 0.2) for s in (-1, 1) for z in (0.06, 0.2)]
    crown = [((x, -0.1, 0.62), (x * 2.5, -0.6, 1), 0.2) for x in (-0.12, 0.0, 0.12)] + [((x, 0.36, 0.3), (x, 1, -0.6), 0.24) for x in (-0.22, 0.0, 0.22)]
    blob('skull', [((0, 0, 0.28), (0.46, 0.41, 0.37)), ((0, -0.05, 0.14), (0.45, 0.37, 0.27)), ((-0.17, -0.3, 0.4), (0.15, 0.11, 0.08)), ((0.17, -0.3, 0.4), (0.15, 0.11, 0.08))], fur, head, cheeks + crown)
    for s in (-1, 1):
        ball('ear', (s * 0.35, 0.05, 0.6), (0.155, 0.1, 0.16), fur, head)
        ball('ear in', (s * 0.35, -0.035, 0.6), (0.09, 0.05, 0.1), pale, head)
        ball('eye white', (s * 0.165, -0.365, 0.3), (0.09, 0.055, 0.085), shine, head)
        ball('eye', (s * 0.15, -0.405, 0.295), (0.055, 0.035, 0.062), ink, head)
        ball('glint', (s * 0.15 - 0.02, -0.437, 0.32), (0.018, 0.012, 0.018), shine, head)
        ball('brow', (s * 0.175, -0.375, 0.405), (0.155, 0.06, 0.048), dark, head, rot=(0.2, s * -0.42, s * 0.3))
        ball('fang', (s * 0.105, -0.545, 0.0), (0.032, 0.03, 0.075), tooth, head)
    blob('muzzle', [((0, -0.4, 0.14), (0.235, 0.2, 0.15)), ((-0.09, -0.46, 0.11), (0.14, 0.13, 0.12)), ((0.09, -0.46, 0.11), (0.14, 0.13, 0.12))], pale, head)
    blob('jaw', [((0, -0.37, 0.01), (0.18, 0.17, 0.09))], pale, head)
    ball('mouth', (0, -0.45, 0.035), (0.155, 0.1, 0.03), ink, head)
    ball('nose', (0, -0.6, 0.215), (0.1, 0.065, 0.07), ink, head)
    ball('nose glint', (-0.03, -0.655, 0.245), (0.026, 0.012, 0.014), shine, head)

    for s, side in ((-1, 'R'), (1, 'L')):
        # arm: shoulder, then elbow
        arm = J['arm' + side] = pivot('arm' + side, (s * 0.62, 0.0, 0.5), torso)
        blob('upper', [((s * 0.06, 0, -0.08), (0.24, 0.25, 0.26)), ((s * 0.1, -0.01, -0.3), (0.2, 0.21, 0.24))], fur, arm)
        plate('pauldron', (s * 0.07, 0, 0.03), (0.33, 0.33, 0.28), blue, arm, low=-0.05)
        ring('pauldron trim', (s * 0.07, 0, 0.02), 0.32, 0.04, gold, arm, tilt=0)
        spike('spike', (s * 0.15, 0, 0.26), (s * 0.7, 0, 1), 0.085, 0.26, gold, arm)
        for k in (-1, 1):
            spike('spike', (s * 0.27, k * 0.15, 0.14), (s, k * 0.5, 0.35), 0.06, 0.17, gold, arm)
        fore = J['fore' + side] = pivot('fore' + side, (s * 0.12, -0.02, -0.42), arm)
        shag = [((s * 0.17, 0.04, z), (s, 0.4, -0.7), 0.16) for z in (-0.02, -0.14)]
        blob('forearm', [((s * 0.01, -0.02, -0.1), (0.21, 0.22, 0.24)), ((0, -0.05, -0.34), (0.25, 0.25, 0.21))], fur, fore, shag)
        ring('bracer', (0, -0.03, -0.16), 0.235, 0.065, steel, fore, height=1.7)
        ring('bracer trim', (0, -0.035, -0.255), 0.245, 0.03, gold, fore)
        for i in (-1, 0, 1):
            ball('claw', (i * 0.12, -0.26 + abs(i) * 0.03, -0.46), (0.042, 0.075, 0.06), claw, fore, rot=(0.7, 0, i * 0.2))
        # leg
        leg = J['leg' + side] = pivot('leg' + side, (s * 0.29, 0.0, -0.08), hips)
        blob('leg', [((s * 0.02, 0, -0.1), (0.26, 0.28, 0.26)), ((s * 0.03, -0.02, -0.33), (0.21, 0.22, 0.2)), ((s * 0.04, -0.12, -0.45), (0.23, 0.31, 0.12))], fur, leg)
        for i in (-1, 0, 1):
            ball('toe', (s * 0.04 + i * 0.125, -0.41 + abs(i) * 0.03, -0.48), (0.042, 0.075, 0.045), claw, leg)
    return J


def rest(J):
    for j in J.values():
        j.rotation_euler = (0, 0, 0)
        j.location = j['home']
    for s, side in ((-1, 'R'), (1, 'L')):
        J['arm' + side].rotation_euler = (0.12, s * -0.2, 0)
        J['fore' + side].rotation_euler = (-0.5, 0, 0)


WALK, STRIKE = 8, 8
SPAN, LIFT = 3.6, 1.05
STRIDE = 0.9  # tiles covered by one walk cycle
PORTRAIT = ('strike', 1, 18)  # action, frame, turn for the Card


def pose(J, action, i):
    """`walk` loops. `strike`: 0 is standing ready, 1-2 the wind-up, 3 the blow landing, 4-7 the recovery."""
    rest(J)
    if action == 'walk':
        a = i / WALK * math.tau
        k = math.sin(a)
        J['legR'].rotation_euler.x, J['legL'].rotation_euler.x = -0.55 * k, 0.55 * k
        J['legR'].location.z += 0.1 * max(0, math.cos(a))
        J['legL'].location.z += 0.1 * max(0, -math.cos(a))
        J['armR'].rotation_euler.x += 0.55 * k
        J['armL'].rotation_euler.x -= 0.55 * k
        J['hips'].location.z += 0.05 * abs(math.cos(a)) - 0.02
        J['hips'].rotation_euler = (0.05, 0.07 * math.cos(a), 0.1 * k)
        J['torso'].rotation_euler = (0.08, -0.03 * math.cos(a), -0.2 * k)
        J['head'].rotation_euler = (-0.08, -0.05 * math.cos(a), 0.12 * k)
        return
    # arm lift, elbow, torso lean, torso twist, crouch
    keys = [(0, 0, 0, 0, 0), (-1.5, -0.5, -0.1, -0.25, 0.0), (-2.65, -0.7, -0.2, -0.42, 0.04), (-0.75, 0.25, 0.42, 0.42, -0.1),
            (-0.45, 0.2, 0.46, 0.46, -0.12), (-0.3, 0.1, 0.3, 0.3, -0.07), (-0.12, 0.05, 0.14, 0.14, -0.03), (-0.04, 0, 0.04, 0.05, 0)]
    lift, elbow, lean, twist, crouch = keys[i]
    J['armR'].rotation_euler.x += lift
    J['armR'].rotation_euler.y += 0.25 * min(1, -lift)
    J['foreR'].rotation_euler.x += elbow
    J['armL'].rotation_euler.x += lean * 0.9
    J['torso'].rotation_euler = (lean, 0, twist)
    J['head'].rotation_euler = (-lean * 0.7, 0, -twist * 0.8)
    J['hips'].location.z += crouch * 0.6
    J['hips'].location.y -= 0.12 * max(0, lean)
    J['legL'].rotation_euler.x = -0.35 * max(0, lean)
    J['legR'].rotation_euler.x = 0.3 * max(0, lean)
