"""The Fox: a duelist with a rapier, a short cape and a great brush of a tail."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 1.25, 3.3, 0.75, 1.1
PORTRAIT = ('strike', 1, 24)


def build(team):
    M = common(team)
    fur, white, sock = mat('fox', '#ff7d1f', 0.8, mottle=0.12), mat('fox white', '#fff3df', 0.8), mat('sock', '#4a2618', 0.8)
    J = rig.biped(0.46, 0.12, 0.12, (0.25, 0.28), 0.18, 0.4, arms=((-0.5, 0.35), (0.5, -0.5)), elbows=(-0.9, -0.9))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('hips', [((0, 0, 0.0), (0.2, 0.18, 0.15))], M['leather'], hips)
    ring('belt', (0, 0, 0.09), 0.18, 0.036, M['gold'], hips, squash=0.9)
    blob('coat', [((0, 0, 0.1), (0.21, 0.17, 0.2)), ((0, 0, 0.25), (0.23, 0.17, 0.12))], M['cloth'], torso)
    blob('ruff', [((0, -0.1, 0.3), (0.15, 0.1, 0.1)), ((0, -0.15, 0.2), (0.09, 0.06, 0.1))], white, torso, [((x, -0.16, 0.2), (x, -0.6, -1), 0.12) for x in (-0.06, 0, 0.06)])
    J['cape'] = pivot('cape', (0, 0.14, 0.34), torso, (0.3, 0, 0))
    slab('cape', [(-0.2, 0), (0.2, 0), (0.29, -0.42), (0.1, -0.36), (0, -0.46), (-0.1, -0.36), (-0.29, -0.42)], 0.035, M['deep'], J['cape'])
    ball('clasp', (0.14, -0.13, 0.34), (0.045, 0.035, 0.045), M['gold'], torso)
    # tail in two joints
    J['tail'] = pivot('tail', (0, 0.14, 0.0), hips, (0.5, 0, 0))
    blob('tail', [((0, 0.12, 0.03), (0.07, 0.13, 0.07)), ((0, 0.28, 0.1), (0.12, 0.15, 0.12)), ((0, 0.43, 0.22), (0.15, 0.15, 0.16))], fur, J['tail'], [((s * 0.08, 0.42, 0.2), (s, 0.3, 0.6), 0.16) for s in (-1, 1)])
    blob('tail tip', [((0, 0.5, 0.35), (0.125, 0.12, 0.13)), ((0, 0.52, 0.47), (0.07, 0.07, 0.1))], white, J['tail'], [((0, 0.52, 0.5), (0, 0.1, 1), 0.12)])
    # head
    blob('skull', [((0, 0, 0.2), (0.255, 0.23, 0.2)), ((0, -0.18, 0.13), (0.13, 0.17, 0.095))], fur, head, [((s * 0.2, -0.02, 0.12), (s, -0.1, -0.4), 0.2) for s in (-1, 1)] + [((s * 0.03, -0.12, 0.37), (s * 0.4, -0.6, 1), 0.1) for s in (-1, 1)])
    blob('jowls', [((0, -0.2, 0.075), (0.125, 0.17, 0.06)), ((-0.14, -0.1, 0.09), (0.1, 0.1, 0.06)), ((0.14, -0.1, 0.09), (0.1, 0.1, 0.06))], white, head)
    ball('nose', (0, -0.36, 0.145), (0.045, 0.04, 0.04), M['ink'], head)
    eyes(M, head, -0.2, 0.235, 0.105, 0.045, brow=sock)
    for s in (-1, 1):
        blob('ear', [((s * 0.17, 0.03, 0.38), (0.085, 0.05, 0.1)), ((s * 0.19, 0.03, 0.48), (0.05, 0.035, 0.09)), ((s * 0.2, 0.03, 0.56), (0.022, 0.022, 0.05))], fur, head)
        blob('ear in', [((s * 0.17, -0.015, 0.39), (0.045, 0.025, 0.07)), ((s * 0.185, -0.005, 0.47), (0.025, 0.018, 0.05))], sock, head)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('sleeve', [((0, 0, -0.02), (0.1, 0.1, 0.09)), ((0, 0, -0.12), (0.075, 0.075, 0.1))], M['cloth'], arm)
        blob('forearm', [((0, 0, -0.05), (0.06, 0.06, 0.09))], fur, fore)
        blob('paw', [((0, 0, -0.17), (0.075, 0.075, 0.08))], sock, fore)
        blob('leg', [((0, 0, -0.1), (0.1, 0.105, 0.14)), ((0, 0.02, -0.24), (0.065, 0.07, 0.1))], fur, leg)
        blob('boot', [((0, 0, -0.32), (0.085, 0.09, 0.1)), ((0, -0.06, -0.4), (0.09, 0.14, 0.06))], M['leather'], leg)
    f = rig.grip(J, 'R', 0.18, 0.85, -0.4)
    rod('grip', (0, 0.09, -0.18), (0, -0.09, -0.18), 0.03, M['leather'], f)
    ball('guard', (0, -0.11, -0.18), (0.1, 0.035, 0.1), M['gold'], f)
    ball('pommel', (0, 0.11, -0.18), (0.04, 0.04, 0.04), M['gold'], f)
    rod('blade', (0, -0.12, -0.18), (0, -0.92, -0.18), 0.034, M['steel'], f, 0.008)
    return J


def pose(J, action, i):
    rig.rest(J)
    a = i / 8 * math.tau
    if action == 'walk':
        rig.walk(J, i, stride=0.8, swing=(0.2, 0.4), bob=0.07)
        rig.turn(J, 'torso', 0.12)
        rig.turn(J, 'cape', 0.45 + 0.1 * math.sin(2 * a))
        rig.turn(J, 'tail', -0.2, 0, 0.3 * math.sin(a))
    else:
        rig.keys(J, i, rig.THRUST)
        f = rig.follow(1, 0, -0.3)[i]
        J['spin'].location.y -= 0.16 * f
        rig.turn(J, 'cape', 0.4 * max(0, f))
        rig.turn(J, 'tail', -0.3 * f)
