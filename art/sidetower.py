"""A Side Tower with its archer, who turns to face the target while the walls stay put."""
import archers
import rig
import towers
from kit import common, pivot

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, CARD = 0, 8, 1, 5, 1.2, 1.1, False


def build(team):
    J = {'root': pivot('root', (0, 0, 0))}
    top = towers.keep(common(team), J['root'], 0.98, 1.6, 1.14, 4, 0.72)
    J['turn'] = pivot('turn', (0, -0.2, top), J['root'])
    J['guard'] = archers.build(team)
    J['guard']['root'].parent = J['turn']
    J['guard']['root'].scale = (1.3,) * 3
    return J


def pose(J, action, i):
    archers.pose(J['guard'], action, i)
    J['guard']['root'].scale = (1.3,) * 3
