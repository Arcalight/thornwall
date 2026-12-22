"""The King Tower. The old bear king dozes until something wakes him; the walk's only frame is him asleep."""
import math
import bear
import towers
from kit import ball, blob, common, mat, pivot, ring, rod, slab, spike

WALK, STRIKE, STRIDE, SPAN, LIFT, SCALE, CARD = 1, 8, 1, 6.2, 1.5, 1.1, False


def build(team):
    M = common(team)
    J = {'root': pivot('root', (0, 0, 0))}
    top = towers.keep(M, J['root'], 1.28, 1.75, 1.48, 5, 0.95)
    for s in (-1, 1): # flags on the back corners
        x, y = s * 1.35, 1.35
        rod('pole', (x, y, top), (x, y, top + 1.25), 0.045, M['gold'], J['root'])
        slab('flag', [(0, 0), (0, -0.42), (s * 0.3, -0.34), (s * 0.55, -0.4), (s * 0.5, -0.2), (s * 0.55, 0)], 0.03, M['team'], J['root'], (x, y, top + 1.22))
    J['turn'] = pivot('turn', (0, -0.05, top - 0.1), J['root'])
    J['king'] = K = bear.build(team)
    K['root'].parent = J['turn']
    h = K['head']
    ring('crown', (0, 0.02, 0.6), 0.27, 0.05, M['gold'], h, height=1.5)
    for k in range(7):
        a = k / 7 * math.tau - math.pi / 2
        spike('point', (0.27 * math.cos(a), 0.02 + 0.27 * math.sin(a), 0.63), (math.cos(a) * 0.25, math.sin(a) * 0.25, 1), 0.075, 0.27, M['gold'], h)
        ball('jewel', (0.31 * math.cos(a), 0.02 + 0.31 * math.sin(a), 0.6), (0.035,) * 3, M['light'], h)
    # closed lids, only shown asleep
    J['lids'] = pivot('lids', (0, 0, 0), h)
    fur = mat('lid', '#8a4c20', 0.85)
    for s in (-1, 1):
        ball('lid', (s * 0.16, -0.375, 0.3), (0.115, 0.095, 0.105), fur, J['lids'])
        rod('lash', (s * 0.08, -0.468, 0.27), (s * 0.24, -0.455, 0.27), 0.016, M['ink'], J['lids'])
    return J


def pose(J, action, i):
    K = J['king']
    bear.pose(K, 'strike', i if action == 'strike' else 0)
    K['root'].scale = (1.02,) * 3
    asleep = action == 'walk'
    J['lids'].scale = (1,) * 3 if asleep else (0.001,) * 3
    if asleep:
        K['head'].rotation_euler = (0.3, 0.12, 0)
        K['torso'].rotation_euler = (0.16, 0, 0)
