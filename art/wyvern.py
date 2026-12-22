"""The Wyvern: a stout young dragon on the wing, breathing fire. The walk is its wingbeat."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, slab, spike, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, LOOP = 8, 8, 1, 4.4, 0.7, 1.05, 1.5
PORTRAIT = ('walk', 1, 24)


def membrane(name, points, material, parent):
    """A thin skin through the points, a little rounded at its edge."""
    import bmesh
    from kit import _object
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in points]
    for k in range(1, len(v) - 1):
        bm.faces.new((v[0], v[k], v[k + 1]))
    o = _object(name, bm, material, parent)
    s = o.modifiers.new('thick', 'SOLIDIFY')
    s.thickness, s.offset = 0.03, 0


def build(team):
    M = common(team)
    scale, belly, dark = mat('scales', '#3fa06a', 0.55, mottle=0.18), mat('belly', '#ffe2a0', 0.6), mat('ridge', '#24634a', 0.6)
    horn, mouth, flame = mat('horn', '#fff0cf', 0.4), mat('mouth', '#c43b3b', 0.6), mat('flame', '#ffa52e', 0.4, glow=1.4)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0.05, 0.5), J['spin'], (0.12, 0, 0))
    blob('body', [((0, 0.12, 0), (0.32, 0.4, 0.33)), ((0, -0.12, 0.14), (0.27, 0.28, 0.27))], scale, b)
    blob('chest', [((0, -0.17, 0.0), (0.22, 0.24, 0.27)), ((0, 0.05, -0.12), (0.24, 0.3, 0.22))], belly, b)
    ring('harness', (0, -0.18, 0.24), 0.255, 0.05, M['team'], b, tilt=0.55)
    ball('medal', (0, -0.44, 0.12), (0.09, 0.045, 0.09), M['gold'], b)
    J['neck'] = n = pivot('neck', (0, -0.25, 0.3), b)
    blob('neck', [((0, -0.02, 0.02), (0.19, 0.19, 0.17)), ((0, -0.08, 0.16), (0.16, 0.16, 0.14))], scale, n)
    J['head'] = h = pivot('head', (0, -0.1, 0.28), n)
    blob('head', [((0, 0, 0.12), (0.27, 0.26, 0.23)), ((0, -0.24, 0.06), (0.2, 0.2, 0.13)), ((0, -0.36, 0.08), (0.15, 0.11, 0.1))], scale, h)
    J['jaw'] = j = pivot('jaw', (0, -0.1, 0.0), h)
    blob('jaw', [((0, -0.14, -0.02), (0.17, 0.22, 0.06))], belly, j)
    ball('tongue', (0, -0.18, 0.03), (0.09, 0.15, 0.025), mouth, j)
    J['flame'] = f = pivot('flame', (0, -0.42, 0.02), h)
    blob('flame', [((0, -0.16, 0), (0.13, 0.17, 0.12)), ((0, -0.36, 0.01), (0.09, 0.14, 0.08))], flame, f, [((x, -0.3, z), (x, -1, z), 0.24) for x, z in ((0.07, 0.03), (-0.07, 0.03), (0, -0.05))])
    eyes(M, h, -0.2, 0.19, 0.145, 0.06, brow=dark)
    for s, side in ((-1, 'R'), (1, 'L')):
        tube('horn', [(s * 0.14, 0.1, 0.28), (s * 0.2, 0.24, 0.4), (s * 0.18, 0.4, 0.44)], 0.06, horn, h)
        spike('ear', (s * 0.24, 0.05, 0.12), (s, 0.5, 0.35), 0.08, 0.26, M['team'], h)
        ball('nostril', (s * 0.06, -0.455, 0.12), (0.025, 0.02, 0.02), M['ink'], h)
        spike('fang', (s * 0.1, -0.4, 0.02), (0, -0.1, -1), 0.028, 0.1, horn, h)
        J['wing' + side] = w = pivot('wing' + side, (s * 0.2, 0.08, 0.24), b)
        wrist, tips = (s * 0.52, -0.16, 0.12), [(s * 1.12, -0.02, 0.0), (s * 1.02, 0.34, -0.04), (s * 0.74, 0.56, -0.05), (s * 0.4, 0.6, -0.04)]
        rod('arm', (0, 0, 0), wrist, 0.075, scale, w, 0.055)
        ball('wrist', wrist, (0.07,) * 3, scale, w)
        spike('thumb', wrist, (s * 0.3, -1, 0.4), 0.045, 0.15, horn, w)
        for t in tips:
            rod('finger', wrist, t, 0.04, scale, w, 0.018)
        edge = [tips[0]]
        for a, c in zip(tips, tips[1:] + [(s * 0.08, 0.42, -0.03)]): # the skin dips between the fingers
            m = tuple((a[k] + c[k]) / 2 * 0.84 + wrist[k] * 0.16 for k in range(3))
            edge += [m, c]
        membrane('wing skin', [wrist] + edge + [(0, 0.04, 0)], M['cloth'], w)
        J['leg' + side] = l = pivot('leg' + side, (s * 0.19, 0.12, -0.24), b, (0.45, 0, 0))
        blob('leg', [((0, 0, 0), (0.12, 0.15, 0.14)), ((0, -0.05, -0.15), (0.075, 0.085, 0.1))], scale, l)
        for k in (-1, 0, 1):
            spike('claw', (k * 0.05, -0.1, -0.2), (k * 0.4, -1, -0.5), 0.032, 0.12, horn, l)
    J['tail'] = t = pivot('tail', (0, 0.45, -0.04), b)
    pts = [(0, -0.02, 0), (0, 0.22, -0.06), (0, 0.44, -0.04), (0, 0.62, 0.07), (0, 0.74, 0.2)]
    for a, c, r in zip(pts, pts[1:], (0.18, 0.135, 0.095, 0.065)):
        rod('tail', a, c, r, scale, t, r * 0.75)
        ball('tail joint', c, (r * 0.76,) * 3, scale, t)
    slab('tail fin', [(-0.16, 0.05), (0, 0.32), (0.16, 0.05), (0, -0.05)], 0.05, M['team'], t, (0, 0.74, 0.18), (-0.5, 0, 0))
    for y, z, parent, r in ((-0.02, 0.41, b, 0.075), (0.16, 0.35, b, 0.08), (0.34, 0.26, b, 0.07), (0.06, 0.17, t, 0.055), (0.24, 0.08, t, 0.045), (0.1, 0.34, h, 0.06)):
        spike('ridge', (0, y, z - 0.04), (0, 0.45, 1), r, r * 2.3, dark, parent)
    return J


def pose(J, action, i):
    rig.rest(J)
    beat = math.sin(i / 8 * math.tau)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['wing' + side].rotation_euler = (0, -s * (0.12 + 0.55 * beat), 0)
    J['spin'].location.z -= 0.07 * beat
    rig.turn(J, 'tail', 0.12 * math.cos(i / 8 * math.tau), 0, 0.15 * beat)
    J['flame'].scale = (0.001,) * 3
    if action == 'strike':
        back = [0, -0.2, -0.38, 0.35, 0.32, 0.2, 0.1, 0.02][i]
        rig.turn(J, 'neck', back)
        rig.turn(J, 'jaw', [0, 0.1, 0.2, 0.55, 0.55, 0.35, 0.12, 0][i])
        if 3 <= i <= 5:
            J['flame'].scale = ((1.1, 1.35, 0.8)[i - 3],) * 3
