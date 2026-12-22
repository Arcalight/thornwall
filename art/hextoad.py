"""The Hex Toad: a fat, warty toad in a crooked hat, spitting curses."""
import math
import rig
from kit import ball, blob, common, mat, pivot, ring, rod, slab, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 1.1, 3.6, 0.7, 1.0
PORTRAIT = ('strike', 3, 24)


def build(team):
    M = common(team)
    skin, belly, wart, eye = mat('toad', '#7fa83a', 0.5, mottle=0.25), mat('belly', '#f0e2a0', 0.6), mat('wart', '#a7487f', 0.5), mat('eye', '#ffcf3a', 0.25, glow=0.4)
    hat, hex_, mouth = mat('hat', '#5b3b7c', 0.8), mat('hex', '#d45cff', 0.3, glow=1.5), mat('mouth', '#8e2f55', 0.6)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0.04, 0.36), J['spin'], (-0.1, 0, 0))
    blob('body', [((0, 0.1, 0), (0.5, 0.5, 0.35)), ((0, -0.12, 0.14), (0.45, 0.38, 0.31))], skin, b)
    blob('belly', [((0, -0.24, -0.04), (0.37, 0.3, 0.26))], belly, b)
    for x, y, z, r in ((-0.3, 0.2, 0.26, 0.08), (0.1, 0.36, 0.28, 0.09), (0.36, 0.12, 0.22, 0.07), (-0.1, 0.52, 0.13, 0.07), (-0.42, -0.02, 0.17, 0.055), (0.26, 0.45, 0.12, 0.06)):
        ball('wart', (x, y, z), (r, r, r * 0.8), wart, b)
    J['head'] = h = pivot('head', (0, -0.22, 0.26), b)
    blob('head', [((0, -0.05, 0.08), (0.42, 0.33, 0.2)), ((-0.24, -0.04, 0.24), (0.16, 0.16, 0.15)), ((0.24, -0.04, 0.24), (0.16, 0.16, 0.15))], skin, h)
    for s in (-1, 1):
        ball('eye', (s * 0.25, -0.13, 0.27), (0.12, 0.09, 0.115), eye, h)
        ball('pupil', (s * 0.245, -0.215, 0.265), (0.065, 0.02, 0.034), M['ink'], h)
        ball('glint', (s * 0.245 - 0.03, -0.225, 0.3), (0.02, 0.012, 0.02), M['white'], h)
        ball('lid', (s * 0.25, -0.11, 0.345), (0.135, 0.105, 0.05), skin, h, rot=(0.35, s * -0.25, 0))
        ball('nostril', (s * 0.06, -0.375, 0.12), (0.02, 0.012, 0.015), M['ink'], h)
    J['jaw'] = j = pivot('jaw', (0, -0.05, 0.02), h)
    blob('jaw', [((0, -0.08, -0.06), (0.38, 0.28, 0.1))], belly, j)
    ball('mouth', (0, -0.1, 0.0), (0.355, 0.26, 0.045), mouth, j)
    J['hex'] = x = pivot('hex', (0, -0.42, 0.02), h)
    ball('hex', (0, 0, 0), (0.13, 0.13, 0.13), hex_, x)
    for k in range(3):
        a = k / 3 * math.tau
        ball('spark', (0.2 * math.cos(a), -0.05, 0.2 * math.sin(a)), (0.045,) * 3, hex_, x)
    J['hat'] = t = pivot('hat', (0.02, 0.05, 0.27), h, (0.1, 0.12, 0))
    ball('brim', (0, 0, 0.03), (0.36, 0.34, 0.04), hat, t)
    blob('cone', [((0, 0, 0.09), (0.2, 0.2, 0.1)), ((0.01, 0.02, 0.22), (0.15, 0.15, 0.12)), ((0.05, 0.05, 0.36), (0.1, 0.1, 0.11)), ((0.14, 0.08, 0.46), (0.075, 0.07, 0.07)), ((0.24, 0.1, 0.47), (0.05, 0.05, 0.05))], hat, t)
    ring('hat band', (0, 0.0, 0.1), 0.195, 0.04, M['team'], t)
    ball('buckle', (0, -0.21, 0.1), (0.06, 0.03, 0.055), M['gold'], t)
    ring('collar', (0, -0.1, 0.13), 0.42, 0.05, M['team'], b, squash=0.85, tilt=0.5)
    ball('charm', (0, -0.52, 0.0), (0.075, 0.04, 0.085), M['gold'], b)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['front' + side] = f = pivot('front' + side, (s * 0.36, -0.22, -0.04), b)
        blob('front', [((s * 0.03, 0, -0.08), (0.12, 0.12, 0.17)), ((s * 0.07, -0.08, -0.27), (0.15, 0.15, 0.05))], skin, f)
        J['back' + side] = k = pivot('back' + side, (s * 0.38, 0.3, -0.05), b)
        blob('back', [((s * 0.06, -0.02, 0), (0.19, 0.27, 0.2)), ((s * 0.12, -0.14, -0.26), (0.17, 0.22, 0.06))], skin, k)
        for q in (-1, 0, 1):
            ball('toe', (s * 0.07 + q * 0.09, -0.22, -0.28), (0.045, 0.06, 0.035), wart, f)
            ball('toe', (s * 0.12 + q * 0.1, -0.35, -0.28), (0.05, 0.07, 0.035), wart, k)
    return J


def pose(J, action, i):
    rig.rest(J)
    J['hex'].scale = (0.001,) * 3
    if action == 'walk': # hops
        up = [0, 0.12, 0.26, 0.32, 0.26, 0.12, 0, -0.03][i]
        lean = [0.05, -0.25, -0.2, 0, 0.16, 0.2, 0.05, 0][i]
        J['spin'].location.z += max(0, up)
        J['body'].rotation_euler.x += lean
        J['body'].location.z += min(0, up)
        for side in 'RL':
            J['back' + side].rotation_euler.x += min(1.0, up * 3.2)
            J['front' + side].rotation_euler.x += -min(0.8, up * 2.2)
    else:
        gulp = [0, 0.5, 1, 0, 0, 0, 0, 0][i]
        spit = [0, 0, 0, 1, 0.9, 0.5, 0.2, 0][i]
        rig.turn(J, 'body', -0.14 * gulp + 0.16 * spit)
        rig.turn(J, 'head', -0.2 * gulp - 0.12 * spit)
        rig.turn(J, 'jaw', 0.55 * spit + 0.06 * gulp)
        J['body'].scale = (1 + 0.08 * gulp, 1 + 0.03 * gulp, 1 + 0.06 * gulp - 0.05 * spit)
        if spit > 0.4:
            J['hex'].scale = (0.75 + 0.5 * spit,) * 3
            J['hex'].location.y -= 0.12 * (i - 3)
