"""The Gnome Sapper: more hat and beard than gnome, running with a lit powder keg."""
import rig
from kit import ball, blob, box, common, eyes, mat, pivot, ring, rod, spike, tube

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.95, 3.1, 0.65, 0.98
PORTRAIT = ('walk', 1, 26)


def build(team):
    M = common(team)
    beard, fire, core = mat('beard', '#ffb04a', 0.8), mat('fire', '#ff7a1a', 0.5, glow=1.2), mat('core', '#ffe27a', 0.4, glow=1.8)
    keg, rosy = mat('keg', '#9c5a2b', 0.65), mat('nose', '#ff9f86', 0.5)
    J = rig.biped(0.25, 0.11, 0.1, (0.22, 0.2), 0.12, 0.26, arms=((-2.5, 0.25), (-2.5, -0.25)), elbows=(-0.35, -0.35))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('seat', [((0, 0, 0.02), (0.22, 0.2, 0.13))], M['leather'], hips)
    blob('coat', [((0, 0, 0.06), (0.24, 0.21, 0.18)), ((0, 0, 0.16), (0.21, 0.18, 0.1))], M['cloth'], torso)
    ring('belt', (0, 0, 0.0), 0.225, 0.04, M['leather'], torso, squash=0.9)
    ball('buckle', (0, -0.215, 0.0), (0.06, 0.03, 0.05), M['gold'], torso)
    ball('face', (0, -0.04, 0.12), (0.22, 0.2, 0.17), M['skin'], head)
    eyes(M, head, -0.225, 0.155, 0.085, 0.042, brow=beard)
    ball('nose', (0, -0.265, 0.09), (0.075, 0.08, 0.065), rosy, head)
    blob('beard', [((0, -0.17, 0.0), (0.2, 0.11, 0.1)), ((0, -0.2, -0.12), (0.14, 0.08, 0.12)), ((-0.085, -0.24, 0.05), (0.09, 0.045, 0.04)), ((0.085, -0.24, 0.05), (0.09, 0.045, 0.04))], beard, head, [((x, -0.2, -0.16), (x * 2, -0.1, -1), 0.14) for x in (-0.08, 0, 0.08)])
    J['hat'] = h = pivot('hat', (0, 0.02, 0.22), head, (-0.25, 0, 0))
    ring('brim', (0, 0, 0.01), 0.2, 0.055, M['deep'], h)
    blob('cap', [((0, 0, 0.05), (0.21, 0.2, 0.1)), ((0, 0.02, 0.15), (0.15, 0.15, 0.1))], M['team'], h, [((0, 0.05, 0.2), (0, 0.9, 0.8), 0.34)])
    ball('bobble', (0, 0.32, 0.4), (0.065,) * 3, M['cream'], h)
    for s, side in ((-1, 'R'), (1, 'L')):
        ball('ear', (s * 0.22, 0, 0.11), (0.06, 0.04, 0.075), M['skin'], head)
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        blob('sleeve', [((0, 0, -0.03), (0.09, 0.09, 0.09)), ((0, 0, -0.1), (0.075, 0.075, 0.08))], M['cloth'], arm)
        blob('mitt', [((0, 0, -0.04), (0.065, 0.065, 0.08)), ((0, 0, -0.14), (0.085, 0.085, 0.08))], M['leather'], fore)
        blob('boot', [((0, -0.06, -0.19), (0.1, 0.16, 0.065)), ((0, 0, -0.1), (0.085, 0.09, 0.1))], M['leather'], leg)
    # the keg, carried overhead behind the hat
    J['keg'] = k = pivot('keg', (0, 0.16, 0.66), torso)
    blob('barrel', [((x, 0, 0), (0.12, r, r)) for x, r in ((-0.26, 0.19), (-0.13, 0.235), (0, 0.25), (0.13, 0.235), (0.26, 0.19))], keg, k)
    for x, r in ((-0.2, 0.225), (0.2, 0.225), (0, 0.255)):
        o = ring('hoop', (x, 0, 0), r, 0.028, M['steel'], k)
        o.rotation_euler = (0, 1.5708, 0)
    ball('bung', (0, -0.24, 0.02), (0.1, 0.04, 0.1), M['team'], k)
    spike('mark', (0, -0.27, -0.03), (0, -0.2, 1), 0.04, 0.1, M['gold'], k)
    tube('fuse', [(0, 0, 0.22), (0.02, 0, 0.34), (0.09, 0, 0.42), (0.17, 0, 0.45)], 0.03, M['cream'], k)
    J['spark'] = s = pivot('spark', (0.18, 0, 0.45), k)
    ball('spark', (0, 0, 0), (0.07,) * 3, core, s)
    for d in ((1, 0, 0.3), (-0.5, 0, 1), (0.5, 0, 1), (0.6, -0.5, -0.6), (0, -1, 0.3), (0, 1, 0.3)):
        spike('ray', (0, 0, 0), d, 0.045, 0.17, fire, s)
    return J


def pose(J, action, i):
    rig.rest(J)
    J['spark'].rotation_euler = (0, i * 0.9, 0)
    J['spark'].scale = ((1.25, 0.85, 1.1, 0.8, 1.3, 0.9, 1.15, 0.8)[i],) * 3
    if action == 'walk':
        rig.walk(J, i, stride=0.85, swing=(0, 0), bob=0.07, sway=0.14, lift=0.09)
    else: # throws it down
        f = [0, -0.2, -0.35, 0.9, 1, 0.7, 0.35, 0.1][i]
        rig.turn(J, 'armR', f)
        rig.turn(J, 'armL', f)
        rig.turn(J, 'torso', 0.2 * f)
        J['keg'].location.y -= 0.45 * max(0, f)
        J['keg'].location.z -= 0.4 * max(0, f)
