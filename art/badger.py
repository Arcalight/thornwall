"""The Badger: a barrel of a fighter who spins a two-headed axe right round."""
import math
import rig
from kit import ball, blob, box, cloth, common, eyes, mat, plate, ring, rod, slab

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 8, 8, 0.85, 3.6, 0.75, 1.05
PORTRAIT = ('walk', 2, 20)


def build(team):
    M = common(team)
    fur, black, white = mat('grey fur', '#827b91', 0.85, mottle=0.2), mat('black fur', '#322d3b', 0.8), mat('white fur', '#fbf8f2', 0.8)
    J = rig.biped(0.38, 0.2, 0.16, (0.42, 0.27), 0.2, 0.4, arms=((-0.45, 0.25), (-0.2, -0.3)), elbows=(-0.95, -0.7))
    hips, torso, head = J['hips'], J['torso'], J['head']
    blob('belly', [((0, 0, 0.05), (0.4, 0.35, 0.27))], fur, hips)
    ring('belt', (0, 0, 0.07), 0.385, 0.06, M['leather'], hips, squash=0.88, height=1.3)
    box('buckle', (0, -0.375, 0.07), (0.1, 0.035, 0.085), M['gold'], hips, bevel=0.03)
    cloth('kilt', (0, -0.365, 0.0), 0.36, 0.27, M['cloth'], M['gold'], hips, lean=-0.14)
    cloth('kilt back', (0, 0.35, 0.0), 0.44, 0.27, M['cloth'], M['gold'], hips, lean=0.14)
    blob('chest', [((0, 0, 0.13), (0.42, 0.34, 0.27)), ((0, 0.03, 0.29), (0.37, 0.28, 0.17))], fur, torso, [((x, 0.28, 0.32), (x, 1, -0.7), 0.2) for x in (-0.2, 0, 0.2)])
    plate('vest', (0, 0, 0.12), (0.455, 0.375, 0.31), M['team'], torso)
    ring('vest trim', (0, 0, 0.27), 0.375, 0.034, M['gold'], torso, squash=0.83)
    # head
    blob('skull', [((0, 0, 0.17), (0.31, 0.27, 0.22)), ((0, -0.22, 0.09), (0.15, 0.18, 0.115))], white, head, [((s * 0.25, 0, 0.1), (s, 0, -0.5), 0.17) for s in (-1, 1)])
    for s in (-1, 1):
        blob('stripe', [((s * 0.135, -0.19, 0.23), (0.07, 0.075, 0.09)), ((s * 0.155, -0.05, 0.31), (0.08, 0.15, 0.09)), ((s * 0.16, 0.12, 0.27), (0.085, 0.14, 0.12)), ((s * 0.09, -0.29, 0.15), (0.045, 0.07, 0.045))], black, head)
        ball('ear', (s * 0.28, 0.03, 0.34), (0.08, 0.055, 0.08), black, head)
        ball('ear tip', (s * 0.3, 0.02, 0.39), (0.05, 0.045, 0.035), white, head)
    blob('nape', [((0, 0.15, 0.13), (0.27, 0.15, 0.17))], fur, head)
    eyes(M, head, -0.25, 0.225, 0.125, 0.042, brow=black)
    ball('nose', (0, -0.395, 0.135), (0.065, 0.045, 0.05), M['ink'], head)
    for s, side in ((-1, 'R'), (1, 'L')):
        arm, fore, leg = J['arm' + side], J['fore' + side], J['leg' + side]
        plate('pauldron', (0, 0, 0.0), (0.19, 0.19, 0.16), M['team'], arm, low=-0.04)
        ring('pauldron trim', (0, 0, -0.03), 0.185, 0.028, M['gold'], arm)
        blob('upper', [((0, 0, -0.07), (0.145, 0.145, 0.17))], fur, arm)
        blob('forearm', [((0, 0, -0.07), (0.13, 0.13, 0.13)), ((0, 0, -0.2), (0.135, 0.135, 0.11))], black, fore)
        ring('bracer', (0, 0, -0.08), 0.135, 0.04, M['steel'], fore, height=1.7)
        blob('leg', [((0, 0, -0.08), (0.17, 0.18, 0.17)), ((0, -0.05, -0.29), (0.16, 0.22, 0.09)), ((0, 0, -0.2), (0.14, 0.15, 0.12))], black, leg)
    f = rig.grip(J, 'R', 0.21, 0.35, -0.5)
    rod('haft', (0, 0.42, -0.21), (0, -0.62, -0.21), 0.042, M['wood'], f)
    ball('butt', (0, 0.44, -0.21), (0.06, 0.06, 0.06), M['gold'], f)
    ball('socket', (0, -0.5, -0.21), (0.08, 0.1, 0.08), M['gold'], f)
    for s in (-1, 1):
        arc = [(s * 0.05, -0.07), (s * 0.05, 0.07)] + [(s * (0.2 + 0.13 * math.cos(t)), 0.23 * math.sin(t)) for t in (1.3, 0.8, 0.3, -0.3, -0.8, -1.3)]
        slab('axe', arc, 0.06, M['steel'], f, (0, -0.5, -0.21), (1.5708, 0, 0))
    return J


def pose(J, action, i):
    rig.rest(J)
    if action == 'walk':
        rig.walk(J, i, stride=0.5, swing=(0.2, 0.4), sway=0.09)
        return
    # arms out, once round; the blow lands early in the spin
    round_ = [0, 0.4, 0.75, -0.6, -2.6, -4.6, -5.8, -math.tau][i]
    out = [0, 0.5, 0.8, 1, 1, 0.9, 0.4, 0][i]
    J['spin'].rotation_euler.z = round_
    J['armR'].rotation_euler = (-0.45 * (1 - out) - 1.35 * out, 0.25 + 0.75 * out, 0)
    J['foreR'].rotation_euler.x = -0.95 * (1 - out)
    J['handR'].rotation_euler = (0.35 + out, 0, -0.5 - 0.7 * out)
    J['armL'].rotation_euler = (-0.2 - 0.3 * out, -0.3 - 0.9 * out, 0)
    J['hips'].location.z -= 0.05 * out
    rig.turn(J, 'torso', 0.12 * out)
