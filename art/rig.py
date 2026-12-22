"""The skeleton shared by everyone who walks on two legs, and the ways they move."""
import math
from kit import pivot

WALK, STRIKE = 8, 8


def biped(hip, legs, chest, shoulder, reach, neck, arms=((0.1, -0.2), (0.1, 0.2)), elbows=(-0.6, -0.6)):
    """hip: height; legs: half the stance; chest: height above the hips; shoulder: (x, z); reach: upper arm; neck: z.
    arms: resting (swing, spread) of the right and left arm; elbows: resting bend. Right is -X."""
    J = {'root': pivot('root', (0, 0, 0))}
    J['spin'] = pivot('spin', (0, 0, 0), J['root'])
    J['hips'] = pivot('hips', (0, 0, hip), J['spin'])
    J['torso'] = pivot('torso', (0, 0, chest), J['hips'])
    J['head'] = pivot('head', (0, 0, neck), J['torso'])
    for n, (s, side) in enumerate(((-1, 'R'), (1, 'L'))):
        J['arm' + side] = pivot('arm' + side, (s * shoulder[0], 0, shoulder[1]), J['torso'], (arms[n][0], arms[n][1], 0))
        J['fore' + side] = pivot('fore' + side, (0, 0, -reach), J['arm' + side], (elbows[n], 0, 0))
        J['leg' + side] = pivot('leg' + side, (s * legs, 0, 0), J['hips'])
    return J


def grip(J, side, reach, x=0.0, z=0.0):
    """A wrist for the hand `reach` below the elbow. Returns the pivot to build the held thing on, in forearm coordinates."""
    J['hand' + side] = pivot('hand' + side, (0, 0, -reach), J['fore' + side], (x, 0, z))
    return pivot('held', (0, 0, reach), J['hand' + side])


def rest(J):
    for j in J.values():
        j.location, j.rotation_euler, j.scale = j['home'], j['rest'], (1, 1, 1)


def turn(J, name, x=0, y=0, z=0):
    r = J[name].rotation_euler
    r.x, r.y, r.z = r.x + x, r.y + y, r.z + z


def walk(J, i, stride=0.6, swing=(0.45, 0.45), bob=0.045, sway=0.06, lift=0.07):
    a = i / WALK * math.tau
    k, c = math.sin(a), math.cos(a)
    turn(J, 'legR', -stride * k)
    turn(J, 'legL', stride * k)
    J['legR'].location.z += lift * max(0, c)
    J['legL'].location.z += lift * max(0, -c)
    turn(J, 'armR', swing[0] * k)
    turn(J, 'armL', -swing[1] * k)
    J['hips'].location.z += bob * abs(c) - bob * 0.4
    turn(J, 'hips', 0.04, sway * c, 0.08 * k)
    turn(J, 'torso', 0.07, -sway * 0.5 * c, -0.16 * k)
    turn(J, 'head', -0.06, -sway * 0.5 * c, 0.1 * k)


def keys(J, i, table):
    """table: joint -> eight (x, y, z) turns, one per frame of the strike."""
    for name, turns in table.items():
        turn(J, name, *turns[i])


def follow(peak, back, windup):
    """Eight frames of one number: still, two of wind-up, the blow, and easing back."""
    return [0, windup * 0.6, windup, peak, peak * 0.95 + back * 0.05, peak * 0.6, peak * 0.28, peak * 0.07]


CHOP = {
    'handR': [(0, 0, 0), (0.3, 0, 0), (0.6, 0, 0.2), (1.05, 0, 0.4), (1.15, 0, 0.4), (0.8, 0, 0.3), (0.35, 0, 0.1), (0.05, 0, 0)],
    'armR': [(0, 0, 0), (-1.3, 0.2, 0), (-2.35, 0.25, 0), (-0.7, 0.3, 0.35), (-0.45, 0.3, 0.45), (-0.3, 0.2, 0.3), (-0.14, 0.1, 0.15), (-0.04, 0, 0)],
    'foreR': [(0, 0, 0), (-0.4, 0, 0), (-0.5, 0, 0), (0.45, 0, 0), (0.4, 0, 0), (0.25, 0, 0), (0.1, 0, 0), (0, 0, 0)],
    'armL': [(0, 0, 0), (0.2, 0, 0), (0.3, 0, 0), (0.45, 0, 0), (0.45, 0, 0), (0.3, 0, 0), (0.15, 0, 0), (0, 0, 0)],
    'torso': [(0, 0, 0), (-0.08, 0, -0.25), (-0.16, 0, -0.4), (0.32, 0, 0.4), (0.35, 0, 0.44), (0.22, 0, 0.3), (0.1, 0, 0.14), (0.02, 0, 0.04)],
    'head': [(0, 0, 0), (0.05, 0, 0.2), (0.08, 0, 0.32), (-0.22, 0, -0.32), (-0.24, 0, -0.35), (-0.15, 0, -0.24), (-0.07, 0, -0.1), (0, 0, 0)],
    'legL': [(0, 0, 0), (0, 0, 0), (-0.1, 0, 0), (-0.4, 0, 0), (-0.4, 0, 0), (-0.25, 0, 0), (-0.1, 0, 0), (0, 0, 0)],
    'legR': [(0, 0, 0), (0, 0, 0), (0.1, 0, 0), (0.35, 0, 0), (0.35, 0, 0), (0.2, 0, 0), (0.1, 0, 0), (0, 0, 0)],
}
THRUST = {
    'handR': [(0, 0, 0), (0.1, 0, 0.2), (0.2, 0, 0.3), (0.75, 0, 0.35), (0.75, 0, 0.35), (0.45, 0, 0.2), (0.2, 0, 0.1), (0.05, 0, 0)],
    'armR': [(0, 0, 0), (0.35, 0, 0), (0.6, 0, 0), (-1.15, 0.2, 0.2), (-1.1, 0.2, 0.2), (-0.7, 0.1, 0.1), (-0.3, 0, 0), (-0.08, 0, 0)],
    'foreR': [(0, 0, 0), (-0.45, 0, 0), (-0.75, 0, 0), (0.85, 0, 0), (0.8, 0, 0), (0.5, 0, 0), (0.2, 0, 0), (0.05, 0, 0)],
    'armL': [(0, 0, 0), (-0.3, 0, 0), (-0.45, 0, 0), (0.8, 0.3, 0), (0.8, 0.3, 0), (0.5, 0.2, 0), (0.2, 0.1, 0), (0, 0, 0)],
    'torso': [(0, 0, 0), (-0.05, 0, -0.3), (-0.08, 0, -0.45), (0.22, 0, 0.5), (0.22, 0, 0.5), (0.14, 0, 0.32), (0.06, 0, 0.14), (0, 0, 0.03)],
    'head': [(0, 0, 0), (0.03, 0, 0.25), (0.04, 0, 0.38), (-0.15, 0, -0.42), (-0.15, 0, -0.42), (-0.1, 0, -0.26), (-0.04, 0, -0.1), (0, 0, 0)],
    'legL': [(0, 0, 0), (0, 0, 0), (0.1, 0, 0), (-0.6, 0, 0), (-0.6, 0, 0), (-0.35, 0, 0), (-0.15, 0, 0), (0, 0, 0)],
    'legR': [(0, 0, 0), (0, 0, 0), (-0.1, 0, 0), (0.5, 0, 0), (0.5, 0, 0), (0.3, 0, 0), (0.12, 0, 0), (0, 0, 0)],
}
CAST = {
    'armR': [(0, 0, 0), (-0.5, 0, 0), (-0.95, 0.1, 0), (-0.75, 0.15, 0.15), (-0.7, 0.15, 0.15), (-0.45, 0.1, 0.1), (-0.2, 0, 0), (-0.05, 0, 0)],
    'foreR': [(0, 0, 0), (-0.3, 0, 0), (-0.55, 0, 0), (0.5, 0, 0), (0.5, 0, 0), (0.3, 0, 0), (0.1, 0, 0), (0, 0, 0)],
    'armL': [(0, 0, 0), (-0.4, -0.2, 0), (-0.7, -0.3, 0), (-1.2, 0, 0), (-1.2, 0, 0), (-0.8, 0, 0), (-0.35, 0, 0), (-0.1, 0, 0)],
    'torso': [(0, 0, 0), (-0.08, 0, -0.12), (-0.18, 0, -0.2), (0.22, 0, 0.18), (0.22, 0, 0.18), (0.14, 0, 0.1), (0.06, 0, 0.04), (0, 0, 0)],
    'head': [(0, 0, 0), (0.04, 0, 0.1), (0.08, 0, 0.16), (-0.12, 0, -0.14), (-0.12, 0, -0.14), (-0.08, 0, -0.08), (-0.03, 0, 0), (0, 0, 0)],
}
# the bow arm already points ahead; the other hand pulls the string back, then flicks away
SHOOT = {
    'armR': [(0, 0, 0), (0.25, -0.1, 0), (0.5, -0.2, 0), (0.75, -0.45, 0), (0.7, -0.4, 0), (0.45, -0.25, 0), (0.2, -0.1, 0), (0.05, 0, 0)],
    'foreR': [(0, 0, 0), (-0.25, 0, 0), (-0.5, 0, 0), (-0.3, 0, 0), (-0.3, 0, 0), (-0.2, 0, 0), (-0.1, 0, 0), (0, 0, 0)],
    'torso': [(0, 0, 0), (-0.03, 0, -0.12), (-0.06, 0, -0.2), (-0.1, 0, -0.1), (-0.06, 0, -0.06), (-0.03, 0, -0.03), (0, 0, 0), (0, 0, 0)],
}
