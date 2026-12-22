"""Thornwall's sound effects: layers of struck metal, wood, stone and moving air, with recorded drums and horns.

    needs what music/compose.py needs, plus scipy
    python sounds/make.py            writes sounds/<name>.mp3

Files are trimmed when loaded (src/sound.js), so the silence an MP3 adds at its start does no harm.
"""
import os
import sys
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'music'))
from compose import SR, play, HORNS, TIMPANI, TAIKO, BASS_DRUM, TRUMPET, TROMBONE, HARP, BELLS, KIT, SNARES, CHOIR, VIOLINS

rnd = np.random.default_rng(11)


def time(s):
    return np.arange(int(s * SR)) / SR


def noise(s):
    return rnd.normal(0, 1, int(s * SR))


def band(y, lo=None, hi=None, order=2):
    if lo:
        y = sosfilt(butter(order, lo, 'high', fs=SR, output='sos'), y)
    if hi:
        y = sosfilt(butter(order, hi, 'low', fs=SR, output='sos'), y)
    return y


def fade(y, attack=0.001, end=0.01):
    n, a, r = len(y), max(1, int(attack * SR)), max(1, int(end * SR))
    y = y.copy()
    y[:min(a, n)] *= np.linspace(0, 1, a)[:n]
    y[-min(r, n):] *= np.linspace(1, 0, r)[-n:]
    return y


def layers(*parts):
    """(seconds to wait, loudness, samples), added together."""
    size = max(int(at * SR) + len(y) for at, _, y in parts)
    out = np.zeros(size)
    for at, gain, y in parts:
        i = int(at * SR)
        out[i:i + len(y)] += gain * y
    return out


def peak(y):
    return y / (np.abs(y).max() + 1e-9)


# ---- materials ----
def pluck(note, s):
    """A gut string: a burst of noise going round a loop as long as one wave, losing its edge each time (Karplus-Strong)."""
    n = int(SR / (440 * 2 ** ((note - 69) / 12)))
    y = np.zeros(int(s * SR))
    y[:n] = band(rnd.uniform(-1, 1, n * 3), None, 4200)[n:2 * n]
    for a in range(n, len(y), n): # one turn of the loop at a time
        turn = y[a - n:a]
        y[a:a + n] = (.994 * (.5 * turn + .5 * np.roll(turn, 1)))[:len(y) - a]
    return peak(fade(y, .001, .05))


def buzz(s, f):
    """Wings: a rough tone that wavers as the bee does."""
    t = time(s)
    wobble = 1 + .05 * np.sin(2 * np.pi * rnd.uniform(4, 8) * t + rnd.uniform(0, 6)) + .02 * np.sin(2 * np.pi * 19 * t)
    turn = np.cumsum(f * wobble) / SR
    y = band(2 * (turn % 1) - 1, 200, 3200) * (.7 + .3 * np.sin(2 * np.pi * rnd.uniform(5, 9) * t))
    return peak(fade(y, s * .25, s * .4))


def modes(freqs, decays, s, knock=0.0):
    """Something solid that rings: each frequency dies away at its own speed."""
    t, y = time(s), 0
    for f, d in zip(freqs, decays):
        y = y + np.sin(2 * np.pi * f * t + rnd.uniform(0, 6)) * np.exp(-t / d) * rnd.uniform(0.6, 1) / (1 + f / 5000)
    if knock:
        y = y + knock * band(noise(s), 1500) * np.exp(-t / 0.004)
    return peak(fade(y))


def steel(f=1150, long=0.22, s=0.6):
    k = np.array([1, 1.51, 2.07, 2.74, 3.43, 4.4, 5.31, 6.6]) * rnd.uniform(0.985, 1.015, 8)
    return modes(f * k, long * np.array([1, .8, .9, .6, .5, .4, .3, .2]), s, 1.6)


def wood(f=320, long=0.045, s=0.3):
    return modes(f * np.array([1, 1.58, 2.41, 3.6, 5.1]), long * np.array([1, .7, .5, .35, .25]), s, 0.8)


def stone(s=0.3, f=210):
    return peak(layers((0, 1, modes(f * np.array([1, 1.37, 1.9, 2.8, 4.3]), [.035, .03, .02, .015, .01], s, 1.2)), (0, .5, band(noise(s), 300, 2600) * np.exp(-time(s) / .03))))


def thump(f=70, drop=2.2, long=0.12, s=0.5):
    """The weight under a blow: a low tone that falls as it fades."""
    t = time(s)
    phase = 2 * np.pi * np.cumsum(f * (1 + (drop - 1) * np.exp(-t / 0.025))) / SR
    y = np.sin(phase) * np.exp(-t / long)
    return peak(fade(np.tanh(1.8 * y), 0.0015))


def air(s, lo, hi, top=0.4, sharp=2.0):
    """Something rushing past: a sweep of filtered noise, loudest at `top` of the way through."""
    t, out, n = time(s), 0, noise(s)
    shape = np.where(t < top * s, (t / (top * s)) ** sharp, np.maximum(0, 1 - (t - top * s) / (s * (1 - top))) ** sharp)
    for k in range(5): # slices of the sweep, crossfaded
        mid = k / 4
        f = lo * (hi / lo) ** mid
        out = out + band(n, f * 0.7, f * 1.5) * np.exp(-((t / s - mid) / 0.22) ** 2)
    return peak(fade(out * shape))


def rubble(s, count, lo=120, hi=1600):
    """Many stones falling, thick at first and then the last few."""
    parts = []
    for _ in range(count):
        at = min(s - 0.35, rnd.exponential(s / 4))
        parts.append((at, rnd.uniform(.25, 1) * (1 - at / s), stone(0.3, rnd.uniform(lo, lo * 3))))
    return peak(band(layers(*parts), 60, hi * 4))


def boom(s=1.4, low=46):
    t = time(s)
    roar = band(np.cumsum(noise(s)) * 0.02, 40, 900) * np.exp(-t / (s * 0.24))
    return peak(layers((0, 1, thump(low, 3, s * 0.2, s)), (0, 1.1, peak(roar)), (0, .4, peak(band(noise(s), 700, 5000) * np.exp(-t / 0.05)))))


def fire(s=0.8):
    t = time(s)
    crackle = band(noise(s) * (rnd.random(len(t)) > 0.994) * 9, 900, 7000)
    return peak(peak(band(noise(s), 180, 1900)) * np.exp(-t / (s * 0.3)) + 0.5 * peak(crackle) * np.exp(-t / (s * 0.4)))


def bow(f=165):
    """A bowstring let go, and the arrow leaving."""
    t = time(0.25)
    twang = sum(np.sin(2 * np.pi * f * k * t * (1 - 0.06 * np.clip(t / .1, 0, 1))) / k for k in range(1, 7)) * np.exp(-t / 0.035)
    return peak(layers((0, 1, fade(twang, .0008)), (0, .4, wood(420, .02, .15)), (0.01, .55, air(0.2, 1200, 3600, .25))))


def shimmer(notes, gap=0.05, s=1.2):
    """Small bells, one after another."""
    return peak(layers(*[(i * gap, 0.8 ** (i % 3), modes(n * np.array([1, 2.76, 5.4]), [.35, .16, .07], s)) for i, n in enumerate(notes)]))


def recorded(instrument, notes, s):
    return peak(fade(play(instrument, notes, s).mean(0), .002, .15))


def voice(pitches, s, throat, rough=0, breath=0.3):
    """An animal's call: a buzzing source gliding through `pitches`, shaped by the resonances of `throat` (frequency, loudness)."""
    t = time(s)
    f = np.interp(t / s, np.linspace(0, 1, len(pitches)), pitches) * (1 + 0.012 * band(noise(s), None, 30) * 8)
    phase = np.cumsum(f) / SR
    source = 2 * (phase % 1) - 1 + breath * noise(s) * 0.7
    if rough: # a growl is a flutter in the throat
        source = source * (0.55 + 0.45 * np.sin(2 * np.pi * rough * t * (1 + 0.1 * np.sin(9 * t))))
    y = sum(gain * band(band(source, c * 0.75), None, c * 1.3) for c, gain in throat)
    return peak(fade(y * np.minimum(1, t / 0.02) * np.minimum(1, (s - t) / (s * 0.45)), 0.004, 0.03))


def whistle(a, b, s):
    t = time(s)
    return fade(np.sin(2 * np.pi * np.cumsum(np.linspace(a, b, len(t))) / SR) * np.sin(np.pi * t / s), 0.002, 0.01)


def hall(y, s=1.0, wet=0.25):
    """A little stone room round a sound."""
    t = time(s)
    tail = band(noise(s), 150, 4200) * np.exp(-6.9 * t / s) * np.clip((t - .01) * 80, 0, 1)
    tail /= np.sqrt((tail ** 2).sum())
    n = len(y) + len(tail)
    out = np.fft.irfft(np.fft.rfft(y, n) * np.fft.rfft(tail, n), n) * wet
    out[:len(y)] += y
    return out


def clang(f, weight=0.7):
    return hall(layers((0, .8, steel(f)), (0.004, .35, steel(f * 1.34, .1, .3)), (0, weight, thump(95, 2, .06, .25))), .5, .2)


D4, F4, A4, D5, FS4 = 62, 65, 69, 74, 66
SOUNDS = {
    'tap': lambda: layers((0, 1, wood(620, .018, .1)), (0, .3, air(.06, 1500, 3000, .2))),
    'deny': lambda: layers((0, 1, wood(150, .05, .25)), (.09, .8, wood(130, .05, .25)), (0, .6, thump(75, 1.4, .05, .25))),
    'troop': lambda: hall(layers((0, 1, thump(62, 2.4, .11, .45)), (.01, .35, band(noise(.3), 200, 1500) * np.exp(-time(.3) / .05)), (.05, .28, steel(1700, .06, .25)), (.11, .5, thump(75, 2, .06, .3))), .5, .18),
    'building': lambda: hall(layers((0, 1, thump(55, 2.2, .13, .5)), (.02, .8, wood(230, .07)), (.13, .7, wood(290, .05)), (.24, .8, wood(250, .06)), (.24, .4, thump(80, 2, .06, .2))), .5, .2),
    'spell': lambda: hall(layers((0, .8, air(.55, 350, 2600, .7)), (.05, .4, shimmer([1175, 1397, 1760, 2349], .06, .7))), .9, .35),
    'arrow': lambda: bow(165),
    'bolt': lambda: layers((0, 1, bow(120)), (0, .7, wood(210, .04, .2)), (0, .5, thump(90, 2, .04, .2))),
    'sling': lambda: hall(layers((0, .5, wood(180, .05)), (.1, 1, wood(120, .09, .4)), (.1, .9, thump(60, 2, .1, .4)), (.12, .6, air(.4, 300, 1100, .3))), .4, .15),
    'spark': lambda: hall(layers((0, 1, air(.28, 500, 2400, .2)), (0, .5, fire(.3)), (0, .5, thump(130, 2.4, .05, .2))), .5, .2),
    'frost': lambda: hall(layers((0, .7, air(.3, 1800, 5200, .2)), (0, .6, shimmer([2093, 2637, 3136], .025, .4))), .7, .3),
    'blade1': lambda: clang(1080), 'blade2': lambda: clang(1290), 'blade3': lambda: clang(930, .9),
    'claw1': lambda: layers((0, 1, thump(105, 2.4, .05, .25)), (0, .7, band(noise(.2), 400, 2600) * np.exp(-time(.2) / .016))),
    'claw2': lambda: layers((0, 1, thump(88, 2.6, .06, .25)), (0, .6, band(noise(.2), 300, 1900) * np.exp(-time(.2) / .022))),
    'peck': lambda: layers((0, 1, wood(760, .012, .08)), (0, .5, air(.07, 1200, 3200, .2))),
    'stone1': lambda: layers((0, 1, stone(.3, 230)), (0, .8, thump(90, 2, .05, .25))),
    'stone2': lambda: layers((0, 1, stone(.3, 180)), (0, .8, thump(80, 2, .06, .25)), (.05, .3, stone(.25, 420))),
    'heavy': lambda: hall(layers((0, 1, thump(52, 3, .14, .6)), (0, .7, stone(.35, 150)), (0, .5, band(noise(.4), 150, 1400) * np.exp(-time(.4) / .06)), (.09, .3, rubble(.5, 6))), .6, .22),
    'spin': lambda: layers((0, 1, air(.3, 350, 1500, .45)), (.1, .35, steel(1500, .08, .25))),
    'fall': lambda: layers((0, .7, thump(80, 1.8, .06, .3)), (.02, .55, band(noise(.35), 250, 1800) * np.exp(-time(.35) / .07)), (.07, .4, thump(65, 1.6, .05, .25))),
    'splinter': lambda: hall(layers((0, 1, thump(60, 2.5, .12, .5)), *[(rnd.uniform(0, .28), rnd.uniform(.4, .9), wood(rnd.uniform(150, 620), .04, .25)) for _ in range(12)], (0, .5, band(noise(.5), 300, 3200) * np.exp(-time(.5) / .08))), .6, .2),
    'tower': lambda: hall(layers((0, 1.1, boom(1.7, 40)), (.05, .9, rubble(2.2, 60)), (.4, .5, boom(1.2, 50)), (0, .7, recorded(TIMPANI, [(0, 38, 1.5, 120)], 2))), 1.6, .3),
    'fireball': lambda: hall(layers((0, 1, boom(1.3, 48)), (0, .7, fire(1.1)), (.1, .3, rubble(.9, 14))), 1.1, .25),
    'rock': lambda: hall(layers((0, 1, thump(56, 2.8, .13, .5)), (0, .9, rubble(.7, 16)), (0, .7, stone(.3, 140))), .7, .2),
    'burst': lambda: hall(layers((0, 1, fire(.5)), (0, .9, thump(80, 3, .09, .4))), .6, .2),
    'rain': lambda: hall(layers(*[(rnd.uniform(0, .3), rnd.uniform(.4, 1), layers((0, 1, wood(rnd.uniform(260, 520), .025, .12)), (0, .6, thump(110, 2, .03, .12)))) for _ in range(20)], (0, .5, air(.35, 1400, 3600, .2))), .5, .18),
    'grow': lambda: hall(layers((0, .9, air(.6, 220, 1200, .5)), *[(.05 + .06 * k, .5, wood(rnd.uniform(200, 480), .03, .15)) for k in range(8)]), .6, .2),
    'flame': lambda: hall(layers((0, 1, air(.5, 260, 1300, .3)), (0, .8, fire(.55)), (0, .5, thump(85, 2, .1, .4))), .5, .2),
    'seed': lambda: layers((0, .8, wood(520, .03, .15)), (0, .6, air(.16, 700, 2200, .3)), (0, .5, thump(130, 2, .03, .15))),
    'soul': lambda: hall(layers((0, .8, air(.4, 1500, 380, .3)), (0, .6, recorded(CHOIR, [(0, 57, .35, 100), (0, 60, .35, 95)], .6)), (0, .4, thump(95, 1.6, .06, .25))), .9, .35),
    'ballista': lambda: hall(layers((0, 1, bow(78)), (0, .9, thump(68, 2.4, .08, .35)), (0, .7, wood(150, .07, .3)), (.02, .6, air(.35, 500, 2200, .3))), .5, .2),
    'keg': lambda: hall(layers((0, 1.2, boom(1.1, 52)), (0, .6, fire(.7)), *[(rnd.uniform(.04, .4), rnd.uniform(.3, .7), wood(rnd.uniform(180, 560), .04, .2)) for _ in range(9)]), .9, .25),
    'heal': lambda: hall(shimmer([1175, 1480, 1760], .07, .6), .8, .35),
    'rally': lambda: hall(layers((0, 1, recorded(HORNS, [(0, 50, .3, 115), (0, 57, .3, 110), (.3, 57, .95, 124), (.3, 62, .95, 124), (.3, 50, .95, 118)], 1.8)), (0, .7, recorded(TAIKO, [(0, 45, .3, 115), (.3, 45, .5, 125)], 1.2))), 1.4, .4),
    # who has just arrived
    'armour': lambda: hall(layers((0, .8, steel(1500, .07, .25)), (.09, .6, steel(1850, .05, .2)), (.17, .8, steel(1300, .08, .25)), (.02, .5, thump(120, 2, .04, .2))), .4, .15),
    'quiver': lambda: layers(*[(k * .035, .7, wood(rnd.uniform(500, 900), .02, .1)) for k in range(6)], (.05, .4, air(.25, 900, 2600, .4))),
    'growl': lambda: hall(voice([95, 125, 110, 80], .75, [(480, 1), (950, .7), (1900, .3)], rough=27), .5, .15),
    'grunt': lambda: hall(layers((0, 1, voice([90, 105, 70], .3, [(420, 1), (800, .8), (1700, .3)], rough=22)), (.34, .9, voice([105, 120, 65], .42, [(500, 1), (950, .8), (1800, .3)], rough=24))), .6, .2),
    'snort': lambda: layers((0, .9, voice([150, 175, 120], .22, [(600, 1), (1300, .8)], rough=38, breath=.9)), (.24, 1, voice([140, 190, 110], .3, [(650, 1), (1400, .8)], rough=36, breath=.9))),
    'yip': lambda: hall(layers((0, .9, voice([520, 900, 600], .13, [(1100, 1), (2300, .6)], breath=.15)), (.17, 1, voice([560, 1020, 560], .16, [(1200, 1), (2500, .6)], breath=.15))), .4, .15),
    'hoot': lambda: hall(layers((0, .8, voice([350, 390, 370], .17, [(420, 1), (800, .25)], breath=.12)), (.25, 1, voice([360, 410, 330], .45, [(420, 1), (800, .25)], breath=.12))), .9, .3),
    'chirp': lambda: layers(*[(k * .075 + rnd.uniform(0, .02), rnd.uniform(.6, 1), whistle(rnd.uniform(2600, 3300), rnd.uniform(3400, 4300), .06)) for k in range(6)]),
    'rustle': lambda: layers(*[(k * .06, .8, air(.12, 700, 2800, .3)) for k in range(5)], (.05, .5, voice([700, 850, 760], .08, [(1500, 1)], breath=.3)), (.2, .5, voice([720, 900, 760], .08, [(1500, 1)], breath=.3))),
    'magic': lambda: hall(layers((0, .7, air(.5, 500, 2600, .6)), (.08, .6, shimmer([1175, 1760, 1480, 2217], .055, .6)), (0, .4, recorded(HARP, [(k * .05, n, .8, 85) for k, n in enumerate((62, 68, 74, 80))], 1))), .8, .3),
    'bones': lambda: hall(layers(*[(k * .045 + rnd.uniform(0, .02), rnd.uniform(.5, 1), wood(rnd.uniform(650, 1500), .02, .12)) for k in range(9)], (0, .5, recorded(CHOIR, [(0, 50, .5, 95), (0, 53, .5, 90)], .9))), .8, .3),
    'screech': lambda: hall(layers((0, 1, voice([620, 1250, 1050, 520], .6, [(1300, 1), (2600, .8), (3700, .4)], rough=48, breath=.4)), (.1, .4, fire(.5))), .8, .25),
    'fuse': lambda: layers((0, 1, band(noise(.7) * (rnd.random(int(.7 * SR)) > .8), 2200, 7500) * np.exp(-time(.7) / .4) * .5), (0, .6, wood(260, .06, .25)), (.12, .5, voice([430, 620, 540], .13, [(900, 1), (2000, .6)], breath=.2)), (.29, .5, voice([500, 740, 480], .17, [(900, 1), (2000, .6)], breath=.2))),
    'lute': lambda: layers((0, 1, pluck(64, .5)), (.05, .7, pluck(69, .45))),
    'song': lambda: hall(layers(*[(k * .11, 1, pluck(n, .9)) for k, n in enumerate((62, 66, 69, 74, 73, 69, 74))]), .8, .25),
    'croak': lambda: layers((0, 1, voice([210, 330, 180], .2, [(500, 1), (1250, .8)], rough=52, breath=.15)), (.06, .5, air(.2, 900, 2600, .3))),
    'ribbit': lambda: hall(layers((0, .8, voice([150, 210, 170], .2, [(480, 1), (1200, .8)], rough=38)), (.24, 1, voice([170, 300, 200], .28, [(560, 1), (1500, .8)], rough=44))), .4, .15),
    'hex': lambda: hall(layers((0, .8, shimmer([1480, 1245, 1047, 880], .045, .5)), (0, .6, air(.35, 2200, 420, .15)), (0, .6, thump(110, 1.8, .07, .3))), .7, .3),
    'sting': lambda: layers((0, .8, buzz(.12, 240)), (.03, .5, wood(1300, .012, .08))),
    'bees': lambda: layers(*[(rnd.uniform(0, .12), .6, buzz(rnd.uniform(.55, .85), f)) for f in (178, 201, 226, 243, 262)]),
    'ramp': lambda: hall(layers((0, .6, voice([190, 240, 210], .3, [(700, 1), (1500, .7)], rough=70, breath=.1)), *[(.03 * k, .3, steel(1500 + 90 * (k % 3), .03, .12)) for k in range(9)], (.32, 1, wood(130, .1, .45)), (.32, 1, thump(58, 2.2, .14, .5)), (.4, .5, wood(210, .06, .25))), .7, .2),
    'dive': lambda: hall(layers((0, 1, air(.5, 380, 2600, .75)), (0, .35, voice([1500, 1900, 1300], .35, [(2200, 1), (3400, .7)], breath=.3))), .6, .2),
    'gust': lambda: hall(layers((0, 1, air(.9, 240, 1500, .35, 1.4)), (.08, .7, air(.8, 700, 2700, .3, 1.6)), (0, .5, thump(75, 1.6, .12, .4)), *[(.15 + .07 * k, .2, air(.1, 1500, 4000, .3)) for k in range(6)]), .9, .25),
    'shields': lambda: hall(layers((0, 1, wood(170, .07, .3)), (.01, .6, steel(620, .1, .4)), (.13, .9, wood(185, .07, .3)), (.14, .5, steel(690, .1, .4)), (.27, 1, wood(160, .08, .35)), (.27, .8, steel(560, .16, .5)), (.27, .7, thump(75, 2, .09, .35))), .6, .2),
    'treant': lambda: hall(layers((0, 1, voice([75, 100, 85, 62], .8, [(320, 1), (700, .7), (1500, .3)], rough=24)), *[(.08 * k, .45, wood(rnd.uniform(130, 330), .05, .2)) for k in range(8)], *[(.1 + .09 * k, .4, air(.14, 1200, 3600, .3)) for k in range(6)]), .7, .2),
    'eagle': lambda: hall(layers((0, 1, voice([1250, 1900, 1650, 1050], .5, [(1900, 1), (3300, .8)], rough=33, breath=.25)), (.1, .5, air(.4, 420, 1300, .4))), .9, .3),
    'creak': lambda: hall(layers((0, .9, voice([170, 215, 260, 240], .45, [(700, 1), (1500, .7)], rough=60, breath=.1)), (.42, .9, wood(190, .06, .3)), (.42, .6, thump(80, 2, .07, .3))), .4, .15),
    # cards turned over, each Rarity higher and longer than the last
    'flip1': lambda: layers((0, .7, air(.12, 700, 2200, .4)), (.05, .8, recorded(HARP, [(0, 74, .5, 95)], .7))),
    'flip2': lambda: layers((0, .7, air(.12, 700, 2200, .4)), (.05, .9, recorded(HARP, [(0, 74, .6, 100), (.07, 78, .6, 105)], .9))),
    'flip3': lambda: hall(layers((0, .7, air(.15, 700, 2600, .4)), (.05, 1, recorded(HARP, [(k * .06, n, .9, 110) for k, n in enumerate((74, 78, 81, 86))], 1.3)), (.1, .4, shimmer([2349, 2960], .06, .7))), 1, .3),
    'flip4': lambda: hall(layers((0, .8, air(.3, 500, 3000, .6)), (.2, 1, recorded(HORNS, [(0, 62, 1.1, 118), (0, 66, 1.1, 115), (0, 69, 1.1, 118), (0, 50, 1.1, 112)], 1.8)), (.2, .8, recorded(HARP, [(k * .05, n, 1.2, 112) for k, n in enumerate((74, 78, 81, 86, 90, 93, 98))], 1.8)), (.2, .7, thump(62, 2.4, .13, .5)), (.3, .35, shimmer([2349, 2960, 3520, 4699], .07, 1))), 1.5, .35),
    'drum': lambda: hall(layers((0, 1, recorded(TAIKO, [(0, 45, .6, 126)], .9)), (0, .8, thump(70, 2.4, .1, .4)), (0, .5, band(noise(.1), 700, 2600) * np.exp(-time(.1) / .01))), .7, .25),
    'bell': lambda: hall(layers((0, 1, modes(330 * np.array([1, 2, 2.4, 3, 4.1, 5.4]), [.9, .6, .5, .4, .25, .15], 1.6, .8)), (.5, .8, modes(330 * np.array([1, 2, 2.4, 3, 4.1, 5.4]), [.9, .6, .5, .4, .25, .15], 1.6, .8))), 1.2, .25),
    'draw': lambda: hall(layers((0, 1, recorded(HORNS, [(0, 57, .4, 95), (.45, 62, .4, 95), (.9, 64, 1.3, 98), (.9, 57, 1.3, 92)], 2.6)), (.9, .6, recorded(TIMPANI, [(0, 45, 1, 90)], 1.6))), 1.5, .35),
    'coin': lambda: layers((0, 1, steel(2350, .12, .4)), (.07, .9, steel(2800, .16, .5))),
    'chest': lambda: hall(layers((0, .8, wood(140, .1, .4)), (.03, .5, air(.35, 200, 600, .4)), (.2, 1, thump(60, 2, .1, .4)), (.22, .6, wood(180, .07)), *[(.3 + .05 * k, .35, steel(rnd.uniform(2100, 3300), .1, .35)) for k in range(9)], (.3, .6, recorded(HARP, [(k * .055, n, 1.2, 95) for k, n in enumerate((62, 66, 69, 74, 78, 81, 86))], 2))), 1.2, .3),
    'upgrade': lambda: hall(layers((0, 1, clang(760, 1)), (.24, .9, clang(810, 1)), (.48, 1, clang(760, 1)), (.5, .7, recorded(HARP, [(k * .05, n, 1.2, 100) for k, n in enumerate((69, 74, 78, 81, 86))], 1.7))), 1, .25),
    'horn': lambda: hall(recorded(HORNS, [(0, 57, .26, 105), (0, 50, .26, 100), (.28, 62, .9, 118), (.28, 57, .9, 110), (.28, 50, .9, 105)], 1.7), 1.6, .4),
    'alarm': lambda: hall(layers((0, 1, recorded(HORNS, [(0, 62, .2, 115), (.22, 62, .2, 115), (.44, 65, 1, 122), (0, 50, .2, 110), (.22, 50, .2, 110), (.44, 53, 1, 115)], 1.9)), (0, .7, recorded(TIMPANI, [(k * .055, 38, .1, 60 + 3 * k) for k in range(18)], 1.9))), 1.6, .4),
    'cheer': lambda: hall(layers((0, .8, recorded(HORNS, [(0, 57, .3, 110), (0, 62, .3, 110)], .9)), (0, .7, recorded(TAIKO, [(0, 45, .4, 120), (.16, 45, .4, 110), (.32, 45, .4, 125)], 1))), 1, .3),
    'win': lambda: hall(layers((0, 1, recorded(TRUMPET, [(0, 62, .16, 110), (.18, 62, .16, 110), (.36, 66, .16, 112), (.54, 69, .5, 118), (1.08, 66, .16, 112), (1.26, 74, 1.5, 124)], 3.4)),
                                  (0, .9, recorded(HORNS, [(0, 57, .16, 105), (.18, 57, .16, 105), (.36, 62, .16, 108), (.54, 64, .5, 112), (1.08, 62, .16, 108), (1.26, 66, 1.5, 118), (1.26, 57, 1.5, 112)], 3.4)),
                                  (0, .8, recorded(TROMBONE, [(0, 50, .16, 100), (.54, 45, .5, 108), (1.26, 50, 1.5, 115)], 3.4)),
                                  (0, .8, recorded(TIMPANI, [(0, 50, .3, 105), (.54, 45, .3, 110), (1.26, 38, 1.5, 122)] + [(1.3 + k * .05, 50, .1, 50 + 2 * k) for k in range(16)], 3.4)),
                                  (1.26, .35, recorded(KIT, [(0, 49, 2, 105)], 2.2))), 1.8, .35),
    'lose': lambda: hall(layers((0, 1, recorded(HORNS, [(0, 57, .5, 88), (.55, 56, .5, 84), (1.1, 53, .5, 80), (1.65, 50, 1.4, 86), (1.65, 45, 1.4, 80)], 3.6)), (0, .6, recorded(TROMBONE, [(0, 50, .5, 75), (.55, 47, .5, 72), (1.1, 46, .5, 70), (1.65, 38, 1.4, 78)], 3.6)), (1.65, .7, recorded(TIMPANI, [(0, 38, 1.2, 85)], 1.8))), 1.8, .35),
}


STRUCK = {'troop', 'building', 'arrow', 'bolt', 'sling', 'claw1', 'claw2', 'heavy', 'stone1', 'stone2', 'fall', 'ballista', 'splinter', 'rock', 'drum', 'grunt', 'growl'}


def bite(y):
    """A harder edge at the front of a blow, in the range a phone's speaker is best at."""
    loud = np.abs(y).max()
    edge = band(np.tanh(9 * band(y, 90) / loud), 650, 2600)
    front = 0.35 + 0.65 * np.exp(-time(len(y) / SR + 1)[:len(y)] / 0.05)
    return y + 0.75 * loud * edge / (np.abs(edge).max() + 1e-9) * front


def heard(y):
    """Phones cannot play deep notes. Overtones of the weight are added higher up, where the ear still takes them as weight."""
    low, rest = band(y, None, 170), band(y, 150)
    grit = np.tanh(6 * low / (np.abs(low).max() + 1e-9)) * np.abs(low).max()
    rest = rest + 0.9 * band(grit, 190, 1500, 1)
    f, whole = np.fft.rfftfreq(2 * len(y), 1 / SR), np.fft.rfft(low + rest, 2 * len(y))
    deep = np.fft.irfft(whole / (1 + (f / 160) ** 8))[:len(y)]
    clear = np.fft.irfft(whole * (1 - 1 / (1 + (f / 160) ** 8)))[:len(y)]
    a, b = (deep ** 2).sum(), (clear ** 2).sum() + 1e-12
    return deep * min(1, np.sqrt(0.7 * b / a)) + clear # at most two fifths of it is out of a phone's reach


def save(name, y):
    import lameenc
    y = heard(bite(band(y, 38)) if name in STRUCK else band(y, 38))
    n = np.nonzero(np.abs(y) > np.abs(y).max() * 0.004)[0]
    y = fade(y[n[0]:n[-1] + 1], .0005, .03)
    y = np.tanh(1.5 * peak(y)) / np.tanh(1.5) # thicker, without the peak going up
    e = lameenc.Encoder()
    e.set_bit_rate(80); e.set_in_sample_rate(SR); e.set_channels(1); e.set_quality(2)
    data = e.encode((peak(y) * 30000).astype(np.int16).tobytes()) + e.flush()
    with open(os.path.join(HERE, name + '.mp3'), 'wb') as f:
        f.write(data)
    m = np.abs(np.fft.rfft(y)) ** 2
    h = np.fft.rfftfreq(len(y), 1 / SR)
    print(f'{name:9} {len(y) / SR:5.2f} s {len(data) // 1000:3} KB  rms {np.sqrt((y ** 2).mean()):.2f}  below 150 Hz {100 * m[h < 150].sum() / m.sum():3.0f}%  150-1000 {100 * m[(h >= 150) & (h < 1000)].sum() / m.sum():3.0f}%  above {100 * m[h >= 1000].sum() / m.sum():3.0f}%', flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or SOUNDS:
        save(name, SOUNDS[name]())
