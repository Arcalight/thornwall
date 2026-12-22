"""The Griffin Rider: an eagle in front, a lion behind, and a lancer on top. The walk is its wingbeat."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, rod, slab, spike, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, LOOP = 8, 8, 1, 5.0, 1.0, 0.98, 1.4
PORTRAIT = ('walk', 1, 26)


def build(team):
    M = common(team)
    lion, white, brown, beak = mat('lion', '#d99a45', 0.85, mottle=0.18), mat('eagle', '#fff4e0', 0.7, mottle=0.08), mat('feather', '#8a5230', 0.75, mottle=0.2), mat('beak', '#ffb22e', 0.35)
    tip = mat('feather tip', '#54301d', 0.8)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0.05, 0.62), J['spin'])
    blob('body', [((0, 0.26, 0), (0.28, 0.4, 0.27)), ((0, -0.1, 0.04), (0.29, 0.32, 0.29))], lion, b)
    blob('breast', [((0, -0.26, 0.08), (0.27, 0.23, 0.29))], white, b, [((x, -0.44, z), (x, -0.7, -0.8), 0.19) for x, z in ((-0.12, 0.02), (0.12, 0.02), (0, -0.08), (0, 0.13))])
    J['neck'] = n = pivot('neck', (0, -0.3, 0.28), b)
    blob('head', [((0, 0, 0.04), (0.2, 0.2, 0.2)), ((0, -0.08, 0.25), (0.22, 0.23, 0.2))], white, n, [((s * 0.13, 0.1, z), (s * 0.7, 1, 0.1), 0.22) for s in (-1, 1) for z in (0.1, 0.27)] + [((0, 0.12, 0.38), (0, 1, 0.5), 0.24)])
    eyes(M, n, -0.255, 0.29, 0.125, 0.05, brow=brown)
    blob('beak', [((0, -0.33, 0.21), (0.095, 0.13, 0.085)), ((0, -0.45, 0.16), (0.05, 0.06, 0.08))], beak, n)
    ring('collar', (0, -0.0, 0.02), 0.205, 0.045, M['team'], n, tilt=0.4)
    for s in (-1, 1):
        spike('ear', (s * 0.13, 0.0, 0.4), (s * 0.5, 0.35, 1), 0.065, 0.22, brown, n)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['wing' + side] = w = pivot('wing' + side, (s * 0.23, -0.02, 0.18), b)
        for k in range(7): # long flight feathers fanned out, with a row of coverts above
            a, long = 0.05 + k * 0.2, 1.08 - k * 0.095
            slab('flight', [(-0.03, 0), (0.05, 0), (0.105, long * 0.55), (0.05, long), (-0.05, long * 0.9), (-0.075, long * 0.4)], 0.028, brown if k % 2 else tip, w, (s * (0.1 + 0.02 * k), 0.03 * k, -0.012 * k), (-1.5708, 0, s * -(1.5708 - a)))
        for k in range(5):
            a, long = 0.05 + k * 0.24, 0.62 - k * 0.05
            slab('covert', [(-0.05, 0), (0.05, 0), (0.09, long * 0.6), (0, long), (-0.09, long * 0.6)], 0.03, M['team'] if k % 2 == 0 else M['light'], w, (s * 0.06, 0.02 * k, 0.045 - 0.008 * k), (-1.5708, 0, s * -(1.5708 - a)))
        rod('wing arm', (0, 0, 0.03), (s * 0.62, -0.05, 0.04), 0.075, brown, w, 0.04)
        J['front' + side] = f = pivot('front' + side, (s * 0.16, -0.26, -0.14), b, (-0.5, 0, 0))
        rod('talon leg', (0, 0, 0), (0, 0, -0.24), 0.07, beak, f, 0.045)
        for q in (-1, 0, 1):
            spike('talon', (q * 0.04, -0.02, -0.24), (q * 0.6, -1, -0.5), 0.034, 0.15, M['ink'], f)
        J['back' + side] = g = pivot('back' + side, (s * 0.18, 0.46, -0.08), b, (0.7, 0, 0))
        blob('haunch', [((0, 0, -0.02), (0.13, 0.17, 0.17)), ((0, 0.03, -0.22), (0.075, 0.085, 0.13)), ((0, -0.04, -0.34), (0.08, 0.12, 0.05))], lion, g)
    J['tail'] = t = pivot('tail', (0, 0.62, 0.03), b)
    tube('tail', [(0, -0.03, 0), (0, 0.2, 0.0), (0.03, 0.4, 0.09), (0.02, 0.54, 0.24)], 0.06, lion, t)
    blob('tuft', [((0.02, 0.57, 0.3), (0.09, 0.09, 0.11))], brown, t, [((0.02, 0.6, 0.35), (0, 0.4, 1), 0.2)])
    # saddle and rider
    blob('saddle', [((0, 0.12, 0.24), (0.24, 0.24, 0.09))], M['cloth'], b)
    ring('girth', (0, 0.12, 0.0), 0.29, 0.035, M['leather'], b, tilt=1.5708)
    J['rider'] = r = pivot('rider', (0, 0.12, 0.3), b)
    blob('tunic', [((0, 0, 0.1), (0.17, 0.15, 0.17)), ((0, 0, 0.22), (0.175, 0.14, 0.09))], M['steel'], r)
    slab('surcoat', [(-0.08, 0.14), (0.08, 0.14), (0.08, -0.12), (-0.08, -0.12)], 0.03, M['team'], r, (0, -0.155, 0.13), (-0.06, 0, 0))
    ball('rider face', (0, -0.03, 0.43), (0.15, 0.14, 0.145), M['skin'], r)
    for s in (-1, 1):
        ball('eye', (s * 0.055, -0.165, 0.44), (0.026, 0.018, 0.036), M['ink'], r)
        ball('knee', (s * 0.24, -0.07, -0.02), (0.085, 0.15, 0.09), M['deep'], r)
        ball('boot', (s * 0.29, -0.08, -0.19), (0.07, 0.11, 0.12), M['leather'], r)
        ball('helm wing', (s * 0.17, 0.04, 0.52), (0.03, 0.09, 0.12), M['gold'], r, rot=(0.4, s * 0.35, 0))
    blob('helm', [((0, 0.02, 0.51), (0.165, 0.165, 0.11)), ((0, 0.07, 0.42), (0.15, 0.12, 0.12))], M['steel'], r)
    ring('helm rim', (0, 0.0, 0.5), 0.163, 0.024, M['gold'], r)
    slab('plume', [(-0.03, 0), (0.04, 0), (0.14, 0.16), (0.1, 0.27), (0, 0.24)], 0.035, M['team'], r, (0, 0.05, 0.58), (0, 0, 1.5708))
    ball('left arm', (0.19, -0.1, 0.15), (0.06, 0.13, 0.065), M['steel'], r)
    J['lance'] = l = pivot('lance', (-0.21, -0.05, 0.13), r, (0.12, 0, 0.06))
    ball('right arm', (0.01, 0.02, 0.04), (0.065, 0.12, 0.075), M['steel'], l)
    rod('lance', (0, 0.42, 0), (0, -0.85, 0), 0.03, M['cream'], l)
    rod('vamplate', (0, -0.12, 0), (0, -0.2, 0), 0.05, M['gold'], l, 0.095)
    spike('lance point', (0, -0.84, 0), (0, -1, 0), 0.055, 0.24, M['steel'], l)
    slab('pennon', [(0, 0.0), (0.0, 0.16), (0.3, 0.08)], 0.02, M['team'], l, (0, -0.76, 0.0), (0, 0, 1.5708))
    return J


def pose(J, action, i):
    rig.rest(J)
    beat = math.sin(i / 8 * math.tau)
    for s, side in ((-1, 'R'), (1, 'L')):
        J['wing' + side].rotation_euler = (0, -s * (0.12 + 0.55 * beat), 0)
    J['spin'].location.z -= 0.07 * beat
    rig.turn(J, 'tail', 0.12 * beat, 0, 0.2 * math.cos(i / 8 * math.tau))
    if action == 'strike': # stoops: claws forward, lance down
        f = [0, -0.35, -0.6, 1, 0.95, 0.6, 0.28, 0.06][i]
        rig.turn(J, 'body', 0.38 * f)
        rig.turn(J, 'neck', 0.25 * f)
        rig.turn(J, 'lance', 0.3 * f)
        J['lance'].location.y -= 0.24 * max(0, f)
        for side in 'RL':
            rig.turn(J, 'front' + side, -0.75 * f)
            J['wing' + side].rotation_euler.z = (0.35 if side == 'R' else -0.35) * -max(0, f)
