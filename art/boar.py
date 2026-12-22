"""The Boar Rider: a bristling boar at full tilt with a lancer on its back."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, slab, spike, box

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 1.7, 3.9, 0.85, 1.0
PORTRAIT = ('walk', 1, 38)


def build(team):
    M = common(team)
    hide, dark, snout, tusk = mat('hide', '#8a5440', 0.85, mottle=0.25), mat('bristle', '#3d241c', 0.7), mat('snout', '#e69a88', 0.6), mat('tusk', '#fff4d8', 0.35)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0.05, 0.55), J['spin'])
    blob('barrel', [((0, -0.12, 0.05), (0.34, 0.38, 0.34)), ((0, 0.25, 0), (0.31, 0.36, 0.3))], hide, b)
    for k in range(9):
        y = -0.42 + k * 0.115
        if 2 <= k <= 5:
            continue
        spike('bristle', (0, y, 0.28 - abs(k - 3) * 0.012), (0, 0.55, 1), 0.075, 0.24, dark, b)
    rod('tail', (0, 0.56, 0.1), (0, 0.72, 0.24), 0.03, hide, b, 0.02)
    ball('tail tuft', (0, 0.74, 0.27), (0.05, 0.05, 0.07), dark, b)
    J['snoutlift'] = h = pivot('snoutlift', (0, -0.42, 0.06), b)
    blob('head', [((0, -0.1, 0.02), (0.27, 0.26, 0.26)), ((0, -0.32, -0.06), (0.16, 0.2, 0.15))], hide, h, [((s * 0.22, -0.02, -0.06), (s, 0.2, -0.6), 0.17) for s in (-1, 1)])
    ball('snout', (0, -0.5, -0.06), (0.14, 0.06, 0.12), snout, h)
    for s in (-1, 1):
        ball('nostril', (s * 0.055, -0.555, -0.05), (0.025, 0.018, 0.038), M['ink'], h)
        rod('tusk', (s * 0.13, -0.38, -0.13), (s * 0.23, -0.5, -0.06), 0.045, tusk, h, 0.036)
        rod('tusk', (s * 0.23, -0.5, -0.06), (s * 0.23, -0.56, 0.12), 0.036, tusk, h, 0.006)
        spike('ear', (s * 0.17, 0.0, 0.2), (s * 0.8, 0.1, 1), 0.085, 0.24, hide, h)
    eyes(M, h, -0.31, 0.12, 0.115, 0.042, brow=dark)
    for x, y, name in ((-1, -0.28, 'FR'), (1, -0.28, 'FL'), (-1, 0.36, 'BR'), (1, 0.36, 'BL')):
        J['leg' + name] = g = pivot('leg' + name, (x * 0.19, y, -0.12), b)
        blob('leg', [((0, 0, -0.08), (0.12, 0.13, 0.15)), ((0, 0, -0.25), (0.075, 0.08, 0.12))], hide, g)
        rod('hoof', (0, -0.01, -0.43), (0, 0, -0.32), 0.09, M['ink'], g, 0.07)
    # saddle and rider
    blob('saddle', [((0, 0.06, 0.27), (0.27, 0.3, 0.12)), ((0, 0.08, 0.12), (0.36, 0.22, 0.18))], M['team'], b)
    ring('girth', (0, 0.07, 0.02), 0.335, 0.035, M['gold'], b, tilt=1.5708)
    J['torso'] = t = pivot('torso', (0, 0.07, 0.4), b)
    blob('coat', [((0, 0, 0.1), (0.2, 0.17, 0.18)), ((0, 0, 0.24), (0.21, 0.16, 0.11))], M['cloth'], t)
    ring('belt', (0, 0, 0.03), 0.18, 0.036, M['leather'], t, squash=0.9)
    J['head'] = k = pivot('head', (0, -0.01, 0.35), t)
    ball('face', (0, -0.03, 0.15), (0.215, 0.2, 0.19), M['skin'], k)
    eyes(M, k, -0.205, 0.145, 0.085, 0.037)
    blob('moustache', [((s * 0.07, -0.22, 0.06), (0.085, 0.045, 0.035)) for s in (-1, 1)] + [((s * 0.15, -0.2, 0.075), (0.045, 0.03, 0.028)) for s in (-1, 1)], mat('hair', '#c9571f', 0.6), k)
    ball('nose', (0, -0.235, 0.11), (0.038, 0.04, 0.033), M['skin'], k)
    ball('helmet', (0, 0.01, 0.22), (0.24, 0.23, 0.17), M['steel'], k)
    ring('helmet band', (0, 0.0, 0.225), 0.235, 0.032, M['gold'], k, tilt=0.12)
    for s in (-1, 1):
        rod('horn', (s * 0.2, 0, 0.27), (s * 0.33, 0, 0.34), 0.055, tusk, k, 0.045)
        rod('horn', (s * 0.33, 0, 0.34), (s * 0.35, 0, 0.5), 0.045, tusk, k, 0.006)
        side = 'R' if s < 0 else 'L'
        J['arm' + side] = a = pivot('arm' + side, (s * 0.21, 0, 0.26), t, (-0.75 if s > 0 else -0.35, -s * 0.35, 0))
        blob('sleeve', [((0, 0, -0.03), (0.095, 0.095, 0.09)), ((0, 0, -0.13), (0.075, 0.075, 0.09))], M['cloth'], a)
        J['fore' + side] = f = pivot('fore' + side, (0, 0, -0.17), a, (-0.55, 0, 0))
        blob('glove', [((0, 0, -0.06), (0.07, 0.07, 0.09)), ((0, 0, -0.16), (0.08, 0.08, 0.07))], M['leather'], f)
        blob('thigh', [((s * 0.25, -0.08, 0.17), (0.1, 0.17, 0.1)), ((s * 0.32, -0.2, 0.02), (0.075, 0.09, 0.14)), ((s * 0.33, -0.25, -0.12), (0.08, 0.13, 0.06))], M['leather'], b)
    J['handR'] = w = pivot('handR', (0, 0, -0.16), J['foreR'], (0.75, 0, -0.06))
    rod('lance', (0, 0.42, 0), (0, -0.85, 0), 0.045, M['wood'], w, 0.036)
    ring('lance band', (0, -0.24, 0), 0.055, 0.035, M['team'], w, tilt=1.5708)
    spike('lance head', (0, -0.83, 0), (0, -1, 0), 0.085, 0.3, M['steel'], w)
    slab('pennant', [(0, 0), (0, -0.2), (0.3, -0.1)], 0.025, M['team'], w, (0, -0.5, -0.02), (0, 0, 1.5708))
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk': # a gallop: hind pair, then front pair
        a = i / 8 * math.tau
        for name, off in (('FR', 0), ('FL', 0.5), ('BR', math.pi), ('BL', math.pi + 0.5)):
            rig.turn(J, 'leg' + name, 0.85 * math.sin(a + off))
        J['body'].location.z += 0.07 * math.sin(a + 0.6)
        rig.turn(J, 'body', 0.12 * math.cos(a))
        rig.turn(J, 'snoutlift', -0.1 * math.cos(a))
        rig.turn(J, 'torso', 0.18 - 0.1 * math.cos(a - 0.6))
        return
    f = rig.follow(1, 0, -0.5)[i]
    J['body'].location.y -= 0.26 * f
    rig.turn(J, 'body', 0.12 * f)
    rig.turn(J, 'snoutlift', 0.35 * f if f < 0 else -0.45 * f)
    rig.turn(J, 'torso', 0.3 * f)
    rig.turn(J, 'armR', -0.5 * f)
    rig.turn(J, 'foreR', 0.2 * f)
    for name in ('FR', 'FL'):
        rig.turn(J, 'leg' + name, -0.4 * f)
    for name in ('BR', 'BL'):
        rig.turn(J, 'leg' + name, 0.4 * f)
