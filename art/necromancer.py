"""The Necromancer: a tall hood over two cold lights, a tattered robe and a skull-topped staff."""
import math
import rig
from kit import ball, blob, common, mat, pivot, plate, ring, rod, slab, spike, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.7, 3.7, 0.95, 1.1
PORTRAIT = ('strike', 1, 20)


def build(team):
    M = common(team)
    robe, lining, bone = mat('grave robe', '#4b3a63', 0.8), mat('lining', '#2c2140', 0.9), mat('bone', '#f4ecd8', 0.6)
    glow, soul, skin = mat('eye light', '#7dffb0', 0.3, glow=2.2), mat('soul', '#4dffa0', 0.3, glow=1.0), mat('pale skin', '#b9cdb4', 0.6)
    J = rig.biped(0.4, 0.12, 0.2, (0.3, 0.28), 0.18, 0.38, arms=((-0.35, 0.3), (-0.6, -0.35)), elbows=(-0.9, -0.9))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('robe', [((0, 0, z), (0.35 - 0.24 * (z + 0.17), 0.32 - 0.22 * (z + 0.17), 0.12)) for z in (-0.14, -0.07, 0, 0.07, 0.14, 0.2)], robe, hips)
    for k in range(11): # torn hem
        a = k / 11 * math.tau
        slab('tatter', [(-0.1, 0.1), (0.1, 0.1), (0.05, -0.1 - 0.05 * (k % 3)), (0, -0.05), (-0.04, -0.12)], 0.035, robe if k % 2 else lining, hips, (math.sin(a) * 0.31, -math.cos(a) * 0.29, -0.2), (-0.12, 0, a))
    slab('sash', [(-0.1, 0.06), (0.1, 0.06), (0.13, -0.3), (0.05, -0.38), (0, -0.3), (-0.06, -0.4), (-0.13, -0.3)], 0.04, M['cloth'], hips, (0, -0.31, 0.14), (-0.24, 0, 0))
    ring('belt', (0, 0, 0.17), 0.275, 0.045, M['gold'], hips, squash=0.88)
    ball('belt skull', (0, -0.27, 0.17), (0.075, 0.055, 0.07), bone, hips)
    blob('chest', [((0, 0, 0.1), (0.28, 0.23, 0.22)), ((0, 0, 0.24), (0.27, 0.21, 0.11))], robe, torso)
    blob('mantle', [((0, 0.02, 0.27), (0.36, 0.27, 0.1))], M['cloth'], torso)
    for s in (-1, 1): # rib-bone shoulder guards
        for k in range(3):
            tube('rib', [(s * 0.1, -0.24 + k * 0.05, 0.3), (s * 0.3, -0.18 + k * 0.13, 0.4 - 0.02 * k), (s * 0.43, -0.08 + k * 0.13, 0.26)], 0.032, bone, torso)
    ball('shade', (0, -0.06, 0.18), (0.225, 0.2, 0.22), M['ink'], head)
    ball('chin', (0, -0.21, 0.05), (0.1, 0.06, 0.06), skin, head)
    for s in (-1, 1):
        ball('light', (s * 0.085, -0.255, 0.19), (0.05, 0.025, 0.036), glow, head, rot=(0, s * 0.35, 0))
    blob('hood', [((0, 0.09, 0.2), (0.31, 0.27, 0.31)), ((0, 0.12, 0.42), (0.17, 0.2, 0.16)), ((0, 0.26, 0.52), (0.08, 0.14, 0.09)), ((0, -0.07, 0.4), (0.22, 0.2, 0.08)),
                  ((-0.25, -0.05, 0.14), (0.075, 0.19, 0.22)), ((0.25, -0.05, 0.14), (0.075, 0.19, 0.22))], robe, head)
    ring('hood trim', (0, -0.19, 0.2), 0.235, 0.028, M['team'], head, squash=1.0, tilt=1.42)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('sleeve', [((0, 0, -0.03), (0.11, 0.11, 0.1)), ((0, 0, -0.14), (0.1, 0.1, 0.1))], robe, arm)
        blob('cuff', [((0, 0, -0.03), (0.1, 0.1, 0.08)), ((0, 0.04, -0.12), (0.13, 0.17, 0.07))], robe, fore)
        ring('cuff trim', (0, 0.04, -0.15), 0.13, 0.024, M['team'], fore)
        ball('hand', (0, 0, -0.21), (0.07, 0.07, 0.075), skin, fore)
        blob('boot', [((0, -0.06, -0.35), (0.09, 0.15, 0.055)), ((0, 0, -0.24), (0.08, 0.09, 0.12))], lining, leg)
    J['wisp'] = w = pivot('wisp', (0, -0.05, -0.36), J['foreL'])
    blob('wisp', [((0, 0, 0), (0.085, 0.085, 0.085))], soul, w, [((0, 0, 0.05), (0.2, 0, 1), 0.2)])
    f = rig.grip(J, 'R', 0.21, -0.1, -0.35)
    tube('staff', [(0, 0.55, -0.05), (0, 0.2, -0.17), (0, -0.2, -0.22), (0, -0.6, -0.23)], 0.048, lining, f)
    skull = pivot('skull', (0, -0.72, -0.2), f, (1.45, 0, 0))
    skull.rotation_euler = (1.45, 0, 0)
    blob('staff skull', [((0, 0, 0.03), (0.14, 0.14, 0.13)), ((0, -0.06, -0.06), (0.09, 0.08, 0.06))], bone, skull)
    for s in (-1, 1):
        ball('staff eye', (s * 0.055, -0.125, 0.02), (0.042, 0.03, 0.045), soul, skull)
        tube('horn', [(s * 0.11, 0, 0.1), (s * 0.24, 0.02, 0.15), (s * 0.27, 0.0, 0.32)], 0.045, M['gold'], skull)
    return J


def pose(J, action, i):
    rig.rest(J)
    J['wisp'].scale = (1 + 0.12 * math.sin(i / 8 * math.tau),) * 3
    if action == 'walk':
        rig.walk(J, i, stride=0.4, swing=(0.12, 0.15), sway=0.04, bob=0.03)
    else:
        rig.keys(J, i, rig.CAST)
        J['wisp'].scale = ([1, 1.3, 1.7, 0.6, 0.6, 0.7, 0.85, 0.95][i],) * 3
