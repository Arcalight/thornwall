"""Thornwall's original music, written as notes below and played by simple synthesised instruments.

    pip install numpy lameenc
    python music/compose.py          writes music/menu.mp3, music/battle.mp3 and music/battle-rush.mp3

Every piece loops. Tails wrap round to the start, and each file runs on a little past its loop, so the game can loop
a stretch from the middle and never touch the silence an MP3 adds at its ends (see src/music.js).
battle-rush is an extra layer in step with battle, faded in for double Elixir and Overtime.
"""
import os
import re
import sys
import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
CHORDS = {'Dm': 'D F A', 'C': 'C E G', 'Bb': 'Bb D F', 'A': 'A C# E', 'F': 'F A C', 'Gm': 'G Bb D', 'G': 'G B D', 'D': 'D F# A', 'Em': 'E G B', 'Bm': 'B D F#', 'Am': 'A C E'}
rnd = np.random.default_rng(4)


def midi(note):
    n, sign, octave = re.fullmatch(r'([A-G])([#b]?)(\d)', note).groups()
    return 12 * (int(octave) + 1) + STEP[n] + {'#': 1, 'b': -1, '': 0}[sign]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def voicing(chord, low):
    """The chord's three notes, each at the first pitch at or above `low`."""
    out = []
    for n in CHORDS[chord].split():
        m = midi(n + '0')
        while m < low:
            m += 12
        out.append(m)
    return sorted(out)


# ---- instruments: (midi note, seconds) -> samples ----
def shape(n, attack, release):
    e = np.ones(n)
    a, r = min(n // 2, int(attack * SR)), min(n // 2, int(release * SR))
    e[:a] = np.linspace(0, 1, a) ** 0.7
    e[n - r:] *= np.linspace(1, 0, r) ** 1.6
    return e


def harmonics(f, n, level, vibrato=0.0, rate=5.2, detune=0.0):
    t = np.arange(n) / SR
    wob = vibrato * np.clip(t * 3 - 0.4, 0, 1) * np.sin(2 * np.pi * rate * t) / rate
    phase = 2 * np.pi * f * (1 + detune) * (t + wob / (2 * np.pi)) + rnd.uniform(0, 6)
    out = np.zeros(n)
    for k in range(1, 40):
        if f * k > 9000:
            break
        a = level(k, f * k)
        if a > 0.002:
            out += a * np.sin(k * phase)
    return out


def lute(m, d, bright=0.8):
    """A plucked string: a burst of noise going round a loop that softens it."""
    f, n = hz(m), int((d + 1.2) * SR)
    period = SR / f
    size = int(period)
    row = rnd.uniform(-1, 1, size)
    for _ in range(int(3 * (1 - bright)) + 1):
        row = 0.5 * (row + np.roll(row, 1))
    row -= row.mean()
    rows, keep = [], 0.5 ** (1 / (f * 0.35 + 25))
    for _ in range(n // size + 2):
        rows.append(row)
        row = keep * ((1 - 0.2) * row + 0.2 * np.roll(row, 1))
    y = np.concatenate(rows)
    y = np.interp(np.arange(n) * size / period, np.arange(len(y)), y) # tune it between whole samples
    return y / (np.abs(y).max() + 1e-9) * shape(n, 0.001, 0.35)


def flute(m, d):
    f, n = hz(m), int((d + 0.08) * SR)
    y = harmonics(f, n, lambda k, h: {1: 1, 2: 0.4, 3: 0.2, 4: 0.09, 5: 0.04}.get(k, 0), vibrato=0.008)
    breath = np.convolve(rnd.normal(0, 1, n), np.ones(6) / 6, 'same')
    return (y + 0.05 * breath) * shape(n, 0.045, 0.09) * 0.7


def horn(m, d):
    f, n = hz(m), int((d + 0.12) * SR)
    dark = harmonics(f, n, lambda k, h: np.exp(-h / 650), vibrato=0.004)
    bright = harmonics(f, n, lambda k, h: np.exp(-h / 1500) * 0.8)
    t = np.arange(n) / SR
    return (dark + bright * np.exp(-t * 3) * np.clip(t * 25, 0, 1)) * shape(n, 0.05, 0.14) * 0.6


def strings(m, d, attack=0.25):
    f, n = hz(m), int((d + 0.3) * SR)
    roll = lambda k, h: (1 / k) * np.exp(-h / 2600)
    return sum(harmonics(f, n, roll, vibrato=0.005, rate=4.6 + i * 0.5, detune=x) for i, x in enumerate((-0.0022, 0.0004, 0.0025))) * shape(n, attack, 0.35) * 0.3


def bow(m, d):
    """Short, biting strokes."""
    n = int(0.17 * SR)
    y = sum(harmonics(hz(m), n, lambda k, h: (1 / k) * np.exp(-h / 3400), detune=x) for x in (-0.002, 0.002))
    return y * shape(n, 0.008, 0.12) * 0.42


def bass(m, d):
    n = int((d + 0.1) * SR)
    t = np.arange(n) / SR
    y = harmonics(hz(m), n, lambda k, h: np.exp(-h / 320)) * (0.35 + 0.65 * np.exp(-t * 4))
    return y * shape(n, 0.006, 0.1)


def drum(f, long, sweep, noise):
    n = int(long * 5 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (f * t + f * sweep * 0.03 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / long)
    skin = np.convolve(rnd.normal(0, 1, n), np.ones(10) / 10, 'same') * np.exp(-t / 0.018) * noise
    return (body + skin) * shape(n, 0.001, 0.02)


def rattle(long, coarse):
    n = int(long * 6 * SR)
    y = rnd.normal(0, 1, n)
    y = y - np.convolve(y, np.ones(coarse) / coarse, 'same')
    return y * np.exp(-np.arange(n) / SR / long)


KIT = {
    'boom': lambda: drum(58, 0.26, 1.6, 1.6), 'tom': lambda: drum(105, 0.14, 1.0, 1.4), 'high': lambda: drum(155, 0.1, 0.8, 1.3),
    'snare': lambda: 0.55 * rattle(0.06, 7) + 0.5 * np.pad(drum(190, 0.05, 0.5, 1), (0, 100000))[:int(0.36 * SR)],
    'shake': lambda: 0.35 * rattle(0.022, 3), 'clap': lambda: 0.4 * rattle(0.035, 9), 'crash': lambda: 0.4 * rattle(0.4, 4),
}


class Piece:
    def __init__(self, bars, beats, tempo):
        self.beat, self.beats = 60 / tempo, beats
        self.n = round(bars * beats * self.beat * SR)
        self.dry, self.wet = np.zeros(self.n), np.zeros(self.n)

    def add(self, y, bar, beat, gain, room=0.3):
        at = round((bar * self.beats + beat) * self.beat * SR) % self.n
        for to, g in ((self.dry, gain), (self.wet, gain * room)):
            left, i = y, at
            while len(left): # wrap round to the start
                part = left[:self.n - i]
                to[i:i + len(part)] += part * g
                left, i = left[len(part):], 0

    def tune(self, play, bar, text, gain, up=0, room=0.35, unit=0.5, legato=0.95):
        """text: a bar between bars, notes as name:length in half beats; r is a rest."""
        for k, line in enumerate(text.split('|')):
            beat = 0
            for word in line.split():
                name, long = word.split(':')
                long = float(long) * unit
                if name != 'r':
                    self.add(play(midi(name) + up, long * self.beat * legato), bar + k, beat, gain * (1.08 if beat == 0 else 1), room)
                beat += long
            assert abs(beat - self.beats) < 1e-6, (line, beat)

    def hit(self, name, bar, beats, gain, room=0.2):
        for b in beats:
            self.add(KIT[name](), bar, b, gain * rnd.uniform(0.85, 1.05), room)

    def mix(self):
        """Adds a hall, which also wraps round."""
        t = np.arange(int(1.7 * SR)) / SR
        hall = rnd.normal(0, 1, len(t)) * np.exp(-t * 4.2) * np.clip(t * 60, 0, 1)
        hall = np.convolve(hall, np.ones(9) / 9, 'same')
        hall /= np.sqrt((hall ** 2).sum())
        padded = np.zeros(self.n)
        padded[:len(hall)] = hall
        wet = np.fft.irfft(np.fft.rfft(self.wet) * np.fft.rfft(padded), self.n)
        y = self.dry + wet
        f = np.fft.rfft(y)
        f[:int(32 * self.n / SR)] = 0 # nothing useful down there
        h = np.fft.rfftfreq(self.n, 1 / SR)
        f *= 1 + 1.3 / (1 + (1800 / np.maximum(h, 1)) ** 2) # some sparkle for small speakers
        return np.fft.irfft(f, self.n)


# ---- the battle: a march in D minor, 32 bars: verse, verse, chorus, verse ----
VERSE = ['Dm', 'C', 'Bb', 'C', 'Dm', 'C', 'Bb', 'A']
CHORUS = ['F', 'C', 'Gm', 'Dm', 'Bb', 'F', 'C', 'A']
VERSE_TUNE = 'D5:2 F5:1 G5:1 A5:2 G5:1 F5:1 | E5:2 G5:1 E5:1 C5:2 D5:1 E5:1 | F5:3 D5:1 Bb4:2 D5:1 F5:1 | E5:2 D5:1 C5:1 E5:4 | ' \
             'A5:2 D6:1 C6:1 A5:2 G5:1 F5:1 | G5:2 E5:1 G5:1 C6:2 Bb5:1 G5:1 | F5:2 G5:1 A5:1 Bb5:2 A5:1 G5:1 | A5:3 E5:1 C#5:2 E5:2'
VERSE_LOW = 'A4:2 D5:1 E5:1 F5:2 E5:1 D5:1 | C5:2 E5:1 C5:1 G4:2 G4:1 C5:1 | D5:3 Bb4:1 F4:2 Bb4:1 D5:1 | C5:2 Bb4:1 G4:1 C5:4 | ' \
            'F5:2 A5:1 A5:1 F5:2 E5:1 D5:1 | E5:2 C5:1 E5:1 G5:2 G5:1 E5:1 | D5:2 D5:1 F5:1 G5:2 F5:1 D5:1 | E5:3 C#5:1 A4:2 C#5:2'
CHORUS_TUNE = 'A4:3 C5:1 F5:4 | E5:3 D5:1 C5:4 | Bb4:3 D5:1 G5:2 F5:2 | F5:2 E5:1 D5:1 A4:4 | ' \
              'D5:3 F5:1 Bb5:2 A5:2 | A5:2 G5:1 F5:1 C5:4 | E5:2 F5:1 G5:1 C6:2 G5:2 | A5:2 G5:1 E5:1 C#5:4'


def battle():
    p, rush = Piece(32, 4, 132), Piece(32, 4, 132)
    for bar, chord in enumerate(VERSE + VERSE + CHORUS + VERSE):
        part, last = bar // 8, bar % 8 == 7
        mid, low = voicing(chord, 57), midi(CHORDS[chord].split()[0] + '2')
        for i, k in enumerate((0, 1, 2, 1, 0, 2, 1, 2)): # lute, rolling through the chord
            p.add(lute(mid[k] + (12 if i in (3, 7) else 0), 0.3), bar, i * 0.5, 0.2 if i % 2 else 0.27, 0.25)
        for b, m, d in ((0, low, 0.9), (1.5, low, 0.4), (2, low + 7, 0.9), (3.5, low if not last else low + 7, 0.4)):
            p.add(bass(m, d * p.beat), bar, b, 0.42, 0.05)
        p.hit('boom', bar, (0, 2.5) if part != 2 else (0, 1.5, 2.5), 0.5)
        p.hit('tom', bar, (1, 3), 0.26)
        p.hit('shake', bar, [i * 0.5 for i in range(8)], 0.13, 0.05)
        if last:
            p.hit('tom', bar, (3.25, 3.5), 0.3)
            p.hit('high', bar, (3.75,), 0.3)
        if part:
            for m in voicing(chord, 55):
                p.add(strings(m, 4 * p.beat), bar, 0, 0.15 if part != 2 else 0.2, 0.5)
        # the extra layer
        for i in range(8):
            rush.add(bow(mid[(0, 0, 1, 0, 2, 0, 1, 0)[i]], 0), bar, i * 0.5, 0.42 if i % 2 == 0 else 0.3, 0.2)
            rush.add(bow(low + 12, 0), bar, i * 0.5, 0.34, 0.15)
        rush.hit('high', bar, (0.75, 1.75, 2.75, 3.25, 3.75), 0.24)
        rush.hit('tom', bar, (0.5, 1.5, 2, 3.5), 0.3)
        rush.hit('snare', bar, (1, 3), 0.55)
        rush.hit('clap', bar, [i * 0.25 for i in range(16)], 0.09, 0.05)
        for b in (0, 1.5) if bar % 2 == 0 else (0,):
            for m in voicing(chord, 53):
                rush.add(horn(m, 0.22), bar, b, 0.2, 0.5)
        if bar % 8 == 0:
            rush.hit('crash', bar, (0,), 0.3, 0.4)
    p.tune(flute, 0, VERSE_TUNE, 0.3)
    p.tune(flute, 8, VERSE_TUNE, 0.27)
    p.tune(lambda m, d: strings(m, d, 0.05), 8, VERSE_LOW, 0.3)
    p.tune(horn, 16, CHORUS_TUNE, 0.36, up=-12, room=0.55)
    p.tune(flute, 16, CHORUS_TUNE, 0.15)
    p.tune(lambda m, d: strings(m, d, 0.04), 24, VERSE_TUNE, 0.36)
    p.tune(horn, 24, VERSE_LOW, 0.24, up=-12, room=0.55)
    return p.mix(), rush.mix()


# ---- the menu: an easy waltz in G ----
WALTZ = ['G', 'D', 'Em', 'C', 'G', 'D', 'C', 'D', 'Em', 'Bm', 'C', 'G', 'Am', 'D', 'G', 'D']
WALTZ_TUNE = 'B4:2 D5:2 G5:2 | F#5:3 E5:1 D5:2 | E5:2 G5:2 B5:2 | A5:3 G5:1 E5:2 | D5:2 G5:2 B5:2 | A5:3 B5:1 A5:2 | G5:2 E5:2 C5:2 | D5:6 | ' \
             'B5:3 A5:1 G5:2 | F#5:2 D5:2 B4:2 | C5:2 E5:2 G5:2 | D5:4 B4:2 | C5:2 E5:2 A5:2 | G5:2 F#5:2 A5:2 | G5:6 | A4:2 D5:4'


def menu():
    p = Piece(32, 3, 104)
    for bar, chord in enumerate(WALTZ * 2):
        mid, low, again = voicing(chord, 59), midi(CHORDS[chord].split()[0] + '2'), bar >= 16
        p.add(bass(low, 2.6 * p.beat), bar, 0, 0.3, 0.1)
        p.add(lute(low + 12, 0.5), bar, 0, 0.32, 0.35)
        for i, k in enumerate((0, 1, 2, 1, 2)):
            p.add(lute(mid[k] + (12 if i == 4 else 0), 0.4, 0.6), bar, 0.5 + i * 0.5, 0.2, 0.4)
        for m in voicing(chord, 55):
            p.add(strings(m, 3 * p.beat, 0.5), bar, 0, 0.13 if again else 0.1, 0.6)
        if again:
            p.hit('tom', bar, (0,), 0.12)
            p.hit('shake', bar, (1, 2), 0.1, 0.1)
    p.tune(lambda m, d: lute(m, d, 0.9), 0, WALTZ_TUNE, 0.66, room=0.5)
    p.tune(flute, 16, WALTZ_TUNE, 0.25, room=0.55)
    return p.mix()


def save(name, y, gain):
    import lameenc
    y = np.tanh(y * gain * 1.05) / 1.05 # rounds off the odd peak
    y = np.concatenate([y, y[:int(0.6 * SR)]])
    e = lameenc.Encoder()
    e.set_bit_rate(72)
    e.set_in_sample_rate(SR)
    e.set_channels(1)
    e.set_quality(2)
    data = e.encode((y * 32000).astype(np.int16).tobytes()) + e.flush()
    with open(os.path.join(HERE, name + '.mp3'), 'wb') as f:
        f.write(data)
    print(name, 'loop', round((len(y) - int(0.6 * SR)) / SR, 5), 's', len(data) // 1000, 'KB', 'peak', round(float(np.abs(y).max()), 2), 'rms', round(float(np.sqrt((y ** 2).mean())), 3))


if __name__ == '__main__':
    base, rush = battle()
    loud = 0.17 / np.sqrt((base ** 2).mean())
    save('battle', base, loud)
    save('battle-rush', rush, loud * 0.8)
    tune = menu()
    save('menu', tune, 0.13 / np.sqrt((tune ** 2).mean()))
