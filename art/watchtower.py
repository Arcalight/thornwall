"""The Watchtower: a timber lookout with an archer behind the rail."""
import math
import archers
from kit import ball, box, cloth, common, mat, pivot, rod, slab

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE = 0, 8, 1, 4.4, 1.1, 0.95
PORTRAIT = ('strike', 1, 20)


def build(team):
    M = common(team)
    pale = mat('plank', '#c98d4a', 0.7)
    J = {'root': pivot('root', (0, 0, 0))}
    b = J['root']
    H = 1.0
    for x in (-1, 1):
        for y in (-1, 1):
            rod('leg', (x * 0.62, y * 0.62, 0), (x * 0.46, y * 0.46, H), 0.085, M['wood'], b)
            ball('foot', (x * 0.62, y * 0.62, 0.05), (0.13, 0.13, 0.08), mat('stone', '#9d99ad', 0.8), b)
            rod('post', (x * 0.56, y * 0.56, H), (x * 0.56, y * 0.56, H + (0.62 if y < 0 else 0.95)), 0.06, M['wood'], b)
        rod('brace', (x * 0.59, -0.59, 0.2), (x * 0.48, 0.48, 0.88), 0.05, pale, b)
        rod('brace', (x * 0.59, 0.59, 0.2), (x * 0.48, -0.48, 0.88), 0.05, pale, b)
        for y in (-1, 1):
            rod('brace', (x * 0.59, y * 0.59, 0.2), (-x * 0.48, y * 0.48, 0.88), 0.05, pale, b)
    box('deck', (0, 0, H), (0.64, 0.64, 0.06), M['wood'], b)
    for a in range(4):
        c, s = round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2))
        for k in range(5):
            u = -0.48 + k * 0.24
            box('rail', (u * c + 0.62 * s, u * s - 0.62 * c, H + 0.2), (0.105, 0.035, 0.17), pale, b, bevel=0.02, rot=(0, 0, a * math.pi / 2))
    cloth('banner', (0, -0.67, H + 0.22), 0.44, 0.5, M['cloth'], M['gold'], b)
    for x in (-1, 1):
        for y in (-1, 1): # a pennant on each corner post
            top = H + (0.62 if y < 0 else 0.95)
            ball('post top', (x * 0.56, y * 0.56, top), (0.075, 0.075, 0.085), M['gold'], b)
            slab('pennant', [(0, 0), (0, -0.26), (x * 0.36, -0.13)], 0.03, M['team'], b, (x * 0.56, y * 0.56, top - 0.05))
    J['turn'] = pivot('turn', (0, 0, H + 0.06), b)
    J['guard'] = archers.build(team)
    J['guard']['root'].parent = J['turn']
    return J


def pose(J, action, i):
    archers.pose(J['guard'], action, i)
    J['guard']['root'].scale = (1.1,) * 3
