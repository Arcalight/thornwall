"""A Bee out of a Beehive. The walk is its wingbeat."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, LOOP, CARD = 8, 8, 1, 2.0, 0.4, 0.72, 3.2, False


def bee(M, parent, k=1.0):
    """A bee `k` times life size, facing -Y, centred on its parent. Returns its wings."""
    fuzz, dark, wing = mat('fuzz', '#ffc02e', 0.85), mat('stripe', '#33202a', 0.8), mat('wing', '#eaf6ff', 0.2, glow=0.35)
    p = lambda *v: tuple(x * k for x in v)
    ball('body', p(0, 0.12, 0), p(0.23, 0.32, 0.23), fuzz, parent)
    for y, r in ((0.05, 0.222), (0.19, 0.218), (0.31, 0.168)):
        ring('stripe', p(0, y, 0), r * k, 0.04 * k, dark, parent, tilt=1.5708)
    spike('sting', p(0, 0.4, 0), (0, 1, -0.1), 0.055 * k, 0.17 * k, dark, parent)
    ball('head', p(0, -0.24, 0.05), p(0.2, 0.17, 0.19), fuzz, parent)
    ring('scarf', p(0, -0.12, 0.02), 0.17 * k, 0.05 * k, M['team'], parent, tilt=1.45)
    for s in (-1, 1):
        ball('eye', p(s * 0.09, -0.37, 0.09), p(0.06, 0.045, 0.08), M['ink'], parent)
        ball('glint', p(s * 0.09 - 0.02, -0.41, 0.125), p(0.02, 0.015, 0.025), M['white'], parent)
        rod('feeler', p(s * 0.06, -0.28, 0.2), p(s * 0.14, -0.4, 0.36), 0.017 * k, dark, parent)
        ball('feeler tip', p(s * 0.14, -0.4, 0.36), p(0.035, 0.035, 0.035), dark, parent)
    J = {}
    for s, side in ((-1, 'R'), (1, 'L')):
        J['wing' + side] = w = pivot('wing' + side, p(s * 0.08, 0.02, 0.2), parent)
        ball('wing', p(s * 0.24, 0.05, 0.03), p(0.25, 0.145, 0.018), wing, w, rot=(0, 0, s * 0.3))
        ball('wing', p(s * 0.17, 0.2, 0.02), p(0.17, 0.1, 0.016), wing, w, rot=(0, 0, s * 0.7))
    return J


def build(team):
    M = common(team)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0, 0.35), J['spin'])
    J.update(bee(M, b))
    return J


def pose(J, action, i):
    rig.rest(J)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['wing' + side].rotation_euler = (0, s * (0.75 if i % 2 else -0.45), 0)
    J['body'].location.z += 0.03 * math.sin(i / 8 * math.tau)
    if action == 'strike': # tucks in and stings
        f = [0, 0.3, 0.5, -1.1, -1.0, -0.6, -0.25, 0][i]
        J['body'].rotation_euler.x += -f
        J['body'].location.y -= 0.2 * max(0, -f)
