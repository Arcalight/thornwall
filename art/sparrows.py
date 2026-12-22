"""One of the Sparrows: a round little bird in a flying cap. The walk is its wingbeat."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, LOOP = 8, 8, 1, 2.4, 0.35, 0.95, 3.2  # LOOP: wingbeats a second, flying or not
PORTRAIT = ('walk', 1, 28)


def build(team):
    M = common(team)
    brown, dark, pale = mat('sparrow', '#a9622e', 0.8, mottle=0.15), mat('sparrow dark', '#603318', 0.8), mat('sparrow pale', '#f6dcb2', 0.8)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0, 0.34), J['spin'], (0.12, 0, 0))
    blob('body', [((0, 0.06, 0), (0.21, 0.26, 0.2)), ((0, -0.13, 0.13), (0.195, 0.19, 0.18))], brown, b)
    blob('breast', [((0, -0.08, -0.05), (0.175, 0.2, 0.155)), ((0, -0.22, 0.06), (0.12, 0.1, 0.085))], pale, b)
    ring('scarf', (0, -0.09, 0.02), 0.185, 0.045, M['team'], b, tilt=0.7)
    ball('cap', (0, -0.1, 0.2), (0.185, 0.18, 0.135), M['team'], b)
    ring('cap edge', (0, -0.12, 0.185), 0.18, 0.026, M['gold'], b, tilt=0.25)
    for s in (-1, 1):
        ball('goggle rim', (s * 0.085, -0.265, 0.24), (0.075, 0.045, 0.07), M['gold'], b)
        ball('goggle', (s * 0.085, -0.295, 0.245), (0.052, 0.03, 0.05), M['light'], b)
        side = 'R' if s < 0 else 'L'
        J['wing' + side] = w = pivot('wing' + side, (s * 0.16, 0.02, 0.09), b)
        blob('wing', [((s * 0.13, 0.03, 0), (0.17, 0.13, 0.035)), ((s * 0.28, 0.07, 0), (0.14, 0.11, 0.03))], brown, w)
        for k in range(4):
            slab('feather', [(0, 0.045), (s * (0.3 - k * 0.045), 0.03), (s * (0.34 - k * 0.045), 0), (s * (0.3 - k * 0.045), -0.03), (0, -0.045)], 0.022, dark, w, (s * (0.2 - k * 0.05), 0.08 + k * 0.045, -0.012), (1.5708, 0, s * (0.35 + k * 0.32)))
        ball('foot', (s * 0.07, 0.03, -0.2), (0.03, 0.06, 0.025), M['gold'], b)
    eyes(M, b, -0.29, 0.13, 0.085, 0.036, brow=dark)
    spike('beak', (0, -0.29, 0.1), (0, -1, -0.15), 0.055, 0.15, M['gold'], b)
    for x in (-0.07, 0, 0.07):
        slab('tail', [(-0.04, 0), (0.04, 0), (0.05, 0.25), (0, 0.3), (-0.05, 0.25)], 0.022, dark, b, (x, 0.24, 0.04), (-1.25, 0, x * -3))
    return J


def pose(J, action, i):
    rig.rest(J)
    beat = math.sin(i / 8 * math.tau)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['wing' + side].rotation_euler = (0, -s * (0.15 + 0.75 * beat), 0)
    J['spin'].location.z -= 0.05 * beat
    if action == 'strike':
        f = rig.follow(1, 0, -0.5)[i]
        J['spin'].location.y -= 0.26 * f
        J['spin'].location.z -= 0.14 * max(0, f)
        rig.turn(J, 'body', 0.55 * f)
