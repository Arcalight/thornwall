"""The Ballista: a giant crossbow on a timber turntable. Only the bow turns."""
import math
import rig
from kit import ball, box, cloth, common, mat, pivot, ring, rod, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 0, 8, 1, 4.2, 0.75, 1.0
PORTRAIT = ('strike', 0, 34)


def build(team):
    M = common(team)
    pale, stone, cord = mat('plank', '#c98d4a', 0.7), mat('stone', '#9d99ad', 0.8, mottle=0.15), mat('cord', '#fff0d2', 0.6)
    J = {'root': pivot('root', (0, 0, 0))}
    b = J['root']
    for k in range(10): # a ring of stones
        a = k / 10 * math.tau
        box('stone', (math.sin(a) * 0.72, -math.cos(a) * 0.72, 0.13), (0.215, 0.13, 0.14), stone, b, bevel=0.05, rot=(0, 0, a))
    rod('platform', (0, 0, 0.0), (0, 0, 0.27), 0.68, pale, b)
    ring('platform rim', (0, 0, 0.27), 0.66, 0.05, M['wood'], b)
    cloth('banner', (0, -0.87, 0.3), 0.4, 0.3, M['cloth'], M['gold'], b)
    J['turn'] = t = pivot('turn', (0, 0, 0.3), b)
    rod('post', (0, 0, 0), (0, 0, 0.42), 0.15, M['wood'], t, 0.12)
    ring('collar', (0, 0, 0.1), 0.16, 0.045, M['gold'], t)
    for s in (-1, 1):
        rod('strut', (s * 0.34, 0.2, 0.02), (s * 0.08, 0.1, 0.42), 0.06, M['wood'], t)
        slab('shield', [(-0.17, 0.17), (0.17, 0.17), (0.17, -0.02), (0, -0.22), (-0.17, -0.02)], 0.05, M['team'], t, (s * 0.3, -0.24, 0.3), (-0.1, 0, s * 0.45))
        ball('boss', (s * 0.31, -0.29, 0.33), (0.055, 0.04, 0.055), M['gold'], t)
    J['stock'] = q = pivot('stock', (0, 0, 0.52), t, (0.06, 0, 0))
    box('stock', (0, 0.02, 0), (0.1, 0.82, 0.075), M['wood'], q)
    box('groove', (0, 0.0, 0.08), (0.045, 0.8, 0.02), pale, q, bevel=0.01)
    for y in (-0.72, 0.1, 0.78):
        box('strap', (0, y, 0), (0.115, 0.045, 0.09), M['gold'], q, bevel=0.02)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['limb' + side] = l = pivot('limb', (s * 0.09, -0.62, 0.02), q, (0, 0, s * 0.18))
        pts = [(0, 0, 0), (s * 0.32, -0.04, 0), (s * 0.62, 0.04, 0), (s * 0.84, 0.2, 0)]
        for a, c, r in zip(pts, pts[1:], (0.085, 0.072, 0.056)):
            rod('limb', a, c, r, M['team'], l, r * 0.85)
            ball('limb joint', c, (r * 0.87,) * 3, M['team'], l)
        ball('limb tip', pts[-1], (0.07,) * 3, M['gold'], l)
        ring('limb wrap', (s * 0.18, -0.02, 0), 0.085, 0.024, cord, l).rotation_euler = (0, 1.5708, 0)
        J['cord' + side] = pivot('cord' + side, (0, 0, 0), q)
        rod('cord', (0, 0, 0), (0, 0, 1), 0.02, cord, J['cord' + side])
        w = ring('winch', (s * 0.17, 0.62, 0), 0.13, 0.03, M['steel'], q)
        w.rotation_euler = (0, 1.5708, 0)
        for k in range(3):
            a = k / 3 * math.pi
            rod('handle', (s * 0.17, 0.62 - 0.2 * math.cos(a), -0.2 * math.sin(a)), (s * 0.17, 0.62 + 0.2 * math.cos(a), 0.2 * math.sin(a)), 0.022, M['wood'], q)
    J['bolt'] = o = pivot('bolt', (0, 0.42, 0.13), q)
    rod('shaft', (0, 0, 0), (0, -1.2, 0), 0.038, pale, o)
    spike('point', (0, -1.18, 0), (0, -1, 0), 0.09, 0.3, M['steel'], o)
    for a in (0, 1.5708):
        slab('fletch', [(-0.13, 0), (0.13, 0), (0.09, 0.28), (-0.09, 0.28)], 0.025, M['light'], o, (0, 0.0, 0), (1.5708, a, 0))
    return J


def pose(J, action, i):
    rig.rest(J)
    pull = [1, 1, 1.06, 0, 0.05, 0.3, 0.6, 0.85][i] # 1: string drawn back
    J['bolt'].location.y = 0.42 - (0 if i < 3 else 1.6)
    if 3 <= i < 6:
        J['bolt'].scale = (0.001,) * 3
    elif i >= 6:
        J['bolt'].location.y = 0.42
    J['stock'].location.y += [0, 0, 0.03, 0.14, 0.08, 0.03, 0, 0][i]
    from mathutils import Vector
    nock = Vector((0, 0.4 * pull - 0.42 * (1 - pull), 0.11))
    for s, side in ((-1, 'R'), (1, 'L')):
        swing = s * (0.18 + 0.16 * pull)
        J['limb' + side].rotation_euler = (0, 0, swing)
        x, y = s * 0.84, 0.2
        tip = Vector((s * 0.09 + x * math.cos(swing) - y * math.sin(swing), -0.62 + x * math.sin(swing) + y * math.cos(swing), 0.02))
        c, d = J['cord' + side], nock - tip
        c.location, c.scale = tip, (1, 1, d.length)
        c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
