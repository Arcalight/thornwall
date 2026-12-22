"""One of the Hedgehogs: a ball of spines on quick little feet, who butts whatever is in front of him."""
import math
import rig
from kit import ball, blob, common, eyes, mat, pivot, ring, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.8, 2.3, 0.42, 0.95
PORTRAIT = ('walk', 1, 24)


def build(team):
    M = common(team)
    spine, tip, face = mat('spine', '#5b3d33', 0.6), mat('spine tip', '#a88465', 0.5), mat('hog', '#f3c896', 0.75)
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['body'] = b = pivot('body', (0, 0, 0.34), J['spin'])
    blob('coat', [((0, 0.05, 0.03), (0.32, 0.3, 0.29))], spine, b)
    n = 74
    for k in range(n): # spines spread evenly over the back and crown
        z = 1 - 2 * (k + 0.5) / n
        r, a = math.sqrt(1 - z * z), k * 2.39996
        x, y = r * math.cos(a), r * math.sin(a)
        if y < 0.05 and z < 0.55 - y * 0.2 or z < -0.55 or y < -0.6:
            continue
        way = (x, y + 0.35, z + 0.15)
        spike('spine', (x * 0.27, 0.05 + y * 0.25, 0.03 + z * 0.24), way, 0.062, 0.27, spine if k % 3 else tip, b)
    blob('face', [((0, -0.12, 0.0), (0.27, 0.22, 0.235)), ((0, -0.31, -0.03), (0.09, 0.12, 0.075))], face, b)
    ball('nose', (0, -0.43, 0.0), (0.05, 0.045, 0.045), M['ink'], b)
    eyes(M, b, -0.285, 0.065, 0.115, 0.05, brow=spine)
    ring('headband', (0, -0.03, 0.155), 0.262, 0.038, M['team'], b, height=1.4, tilt=0.18)
    for s in (-1, 1):
        ball('ear', (s * 0.2, -0.13, 0.215), (0.065, 0.045, 0.065), face, b)
        spike('ribbon', (s * 0.02, 0.27, 0.12), (s * 0.5, 1, -0.3), 0.05, 0.3, M['team'], b)
        side = 'R' if s < 0 else 'L'
        J['arm' + side] = pivot('arm' + side, (s * 0.21, -0.2, -0.08), b, (-0.5, -s * 0.2, 0))
        blob('paw', [((0, 0, -0.06), (0.055, 0.055, 0.09))], face, J['arm' + side])
        J['leg' + side] = pivot('leg' + side, (s * 0.13, -0.02, 0.18), J['spin'])
        blob('foot', [((0, 0, -0.05), (0.075, 0.08, 0.1)), ((0, -0.05, -0.13), (0.08, 0.13, 0.05))], face, J['leg' + side])
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        a = i / 8 * math.tau
        k, c = math.sin(a), math.cos(a)
        rig.turn(J, 'legR', -0.9 * k)
        rig.turn(J, 'legL', 0.9 * k)
        J['legR'].location.z += 0.05 * max(0, c)
        J['legL'].location.z += 0.05 * max(0, -c)
        rig.turn(J, 'armR', 0.6 * k)
        rig.turn(J, 'armL', -0.6 * k)
        J['body'].location.z += 0.05 * abs(c)
        rig.turn(J, 'body', 0.12, 0.1 * c, 0.08 * k)
        return
    f = rig.follow(1, 0, -0.45)[i]
    J['spin'].location.y -= 0.24 * f
    J['spin'].location.z += [0, 0, 0.02, 0.1, 0.05, 0, 0, 0][i]
    rig.turn(J, 'body', 0.6 * f)
    rig.turn(J, 'armR', -0.8 * f)
    rig.turn(J, 'armL', -0.8 * f)
