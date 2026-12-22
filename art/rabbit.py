"""A Rabbit from the Burrow: all ears and hop, armed with a carrot."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 1.1, 2.4, 0.5, 1.05
PORTRAIT = ('strike', 1, 20)


def build(team):
    M = common(team)
    fur, white, pink = mat('rabbit', '#f1dfc4', 0.85), mat('scut', '#ffffff', 0.9), mat('pink', '#ee9a9a', 0.7)
    carrot, leaf = mat('carrot', '#ff7a1a', 0.5), mat('leaf', '#58a83a', 0.7)
    J = rig.biped(0.24, 0.1, 0.06, (0.15, 0.17), 0.1, 0.23, arms=((-0.6, 0.3), (-0.4, -0.3)), elbows=(-0.7, -0.7))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('body', [((0, 0.02, 0.0), (0.185, 0.18, 0.16)), ((0, 0, 0.14), (0.15, 0.14, 0.13))], fur, hips)
    ball('scut', (0, 0.2, -0.02), (0.085, 0.085, 0.085), white, hips)
    ring('scarf', (0, 0, 0.18), 0.12, 0.055, M['team'], torso)
    spike('scarf end', (0.05, 0.1, 0.18), (0.4, 1, -0.35), 0.055, 0.25, M['team'], torso)
    blob('skull', [((0, -0.02, 0.15), (0.2, 0.18, 0.17)), ((-0.05, -0.16, 0.09), (0.075, 0.07, 0.06)), ((0.05, -0.16, 0.09), (0.075, 0.07, 0.06))], fur, head)
    ball('nose', (0, -0.235, 0.125), (0.032, 0.025, 0.024), pink, head)
    ball('teeth', (0, -0.215, 0.05), (0.035, 0.02, 0.035), white, head)
    eyes(M, head, -0.175, 0.185, 0.085, 0.04, brow=mat('rabbit brow', '#a87a55', 0.8))
    for s, side in ((-1, 'R'), (1, 'L')):
        J['ear' + side] = e = pivot('ear' + side, (s * 0.08, 0.02, 0.28), head, (0.12, s * 0.2, 0))
        blob('ear', [((0, 0, 0.1), (0.055, 0.035, 0.12)), ((0, 0, 0.24), (0.06, 0.035, 0.12)), ((0, 0, 0.33), (0.04, 0.028, 0.08))], fur, e)
        ball('ear in', (0, -0.028, 0.2), (0.032, 0.016, 0.14), pink, e)
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('arm', [((0, 0, -0.04), (0.055, 0.055, 0.08))], fur, arm)
        blob('paw', [((0, 0, -0.05), (0.055, 0.055, 0.075))], fur, fore)
        blob('leg', [((0, 0.02, -0.06), (0.09, 0.11, 0.1)), ((0, -0.07, -0.18), (0.07, 0.17, 0.05))], fur, leg)
    f = rig.grip(J, 'R', 0.07, 0.7, -0.4)
    rod('carrot', (0, 0.1, -0.07), (0, -0.42, -0.07), 0.07, carrot, f, 0.012)
    ball('carrot top', (0, 0.1, -0.07), (0.07, 0.04, 0.07), carrot, f)
    for x, z in ((0, 0.4), (0.5, -0.1), (-0.5, -0.1)):
        spike('leaf', (0, 0.12, -0.07), (x, 1, z), 0.032, 0.17, leaf, f)
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk': # both feet together: a hop
        a = i / 8 * math.tau
        up = max(0, math.sin(a / 2)) ** 1.5
        J['spin'].location.z += 0.2 * up
        for side in 'RL':
            rig.turn(J, 'leg' + side, 0.9 * math.cos(a / 2 + 0.3) * -1 * (1 if up > 0.05 else 0))
            rig.turn(J, 'ear' + side, 0.5 * math.cos(a / 2))
            rig.turn(J, 'arm' + side, -0.3 * up)
        rig.turn(J, 'hips', 0.2 * math.cos(a / 2) * -1)
        return
    rig.keys(J, i, rig.THRUST)
    f = rig.follow(1, 0, -0.3)[i]
    J['spin'].location.y -= 0.16 * f
    rig.turn(J, 'earR', 0.4 * f)
    rig.turn(J, 'earL', 0.4 * f)
