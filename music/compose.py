"""Thornwall's original music: written as notes below, played by recorded instruments, set in a stone hall.

    apt install fluidsynth musescore-general-soundfont      (free recordings, MIT and CC0; see README)
    pip install numpy pyfluidsynth lameenc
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
RECORDINGS = '/usr/share/sounds/sf3/MuseScore_General.sf3'
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
CHORDS = {'Dm': 'D F A', 'C': 'C E G', 'Bb': 'Bb D F', 'A': 'A C# E', 'F': 'F A C', 'Gm': 'G Bb D', 'G': 'G B D', 'D': 'D F# A', 'Em': 'E G B', 'Bm': 'B D F#', 'Am': 'A C E'}
rnd = np.random.default_rng(4)

# (bank, program) of the recordings, and how many seconds before the beat to bow or blow so the note lands on it
VIOLINS, VIOLINS_FAST, VIOLAS, CELLI, CELLI_FAST, BASSES, BASSES_FAST = (20, 49, .09), (20, 48, .03), (30, 49, .09), (40, 49, .09), (40, 48, .03), (50, 49, .08), (50, 48, .03)
HORNS, TRUMPET, TROMBONE, FLUTE, RECORDER, OBOE = (0, 60, .04), (0, 56, .02), (0, 57, .03), (0, 73, .04), (0, 74, .02), (0, 68, .03)
CHOIR, HARP, GUITAR, DULCIMER, TIMPANI, TAIKO, BASS_DRUM, BELLS = (0, 52, .1), (0, 46, 0), (0, 24, 0), (0, 15, 0), (0, 47, 0), (0, 116, 0), (8, 116, 0), (0, 14, 0)
KIT, SNARES = (128, 48, 0), (128, 56, 0)


def midi(note):
    n, sign, octave = re.fullmatch(r'([A-G])([#b]?)(\d)', note).groups()
    return 12 * (int(octave) + 1) + STEP[n] + {'#': 1, 'b': -1, '': 0}[sign]


def voicing(chord, low):
    """The chord's three notes, each at the first pitch at or above `low`."""
    out = []
    for n in CHORDS[chord].split():
        m = midi(n + '0')
        while m < low:
            m += 12
        out.append(m)
    return sorted(out)


def root(chord, octave):
    return midi(CHORDS[chord].split()[0] + str(octave))


def play(instrument, notes, seconds, swell=None):
    """notes: (seconds, midi note, seconds held, loudness 1-127). swell(t) gives 0..1. Returns stereo samples."""
    import fluidsynth
    fs = fluidsynth.Synth(gain=0.5, samplerate=float(SR))
    fs.setting('synth.reverb.active', 0)
    fs.setting('synth.chorus.active', 0)
    bank, program, _ = instrument
    fs.program_select(0, fs.sfload(RECORDINGS), bank, program)
    events = []
    for at, m, held, loud in notes:
        events += [(at, 1, m, loud), (at + held, 0, m, 0)]
    if swell:
        events += [(k * 0.05, 2, 11, int(30 + 97 * max(0, min(1, swell(k * 0.05))))) for k in range(int(seconds / 0.05))]
    out, now = [], 0
    for at, kind, a, b in sorted(events):
        at = min(round(at * SR), round(seconds * SR))
        if at > now:
            out.append(np.frombuffer(np.asarray(fs.get_samples(at - now), dtype=np.int16).tobytes(), np.int16).astype(np.float32))
            now = at
        if kind == 1:
            fs.noteon(0, int(a), int(b))
        elif kind == 0:
            fs.noteoff(0, int(a))
        else:
            fs.cc(0, a, b)
    if round(seconds * SR) > now:
        out.append(fs.get_samples(round(seconds * SR) - now).astype(np.float32))
    fs.delete()
    return np.concatenate(out).reshape(-1, 2).T / 32768


class Piece:
    LEAD, TAIL = 0.5, 6 # seconds rendered before and after the loop, then folded into it

    def __init__(self, bars, beats, tempo):
        self.beat, self.beats, self.bars = 60 / tempo, beats, bars
        self.n = round(bars * beats * self.beat * SR)
        self.dry, self.wet = np.zeros((2, self.n)), np.zeros((2, self.n))

    def part(self, instrument, notes, gain, pan=0.0, room=0.35, swell=None, loose=0.008):
        """notes: (beat from the start, midi note, beats held, loudness 0..1)."""
        timed = []
        for b, m, held, loud in notes:
            at = self.LEAD + b * self.beat - instrument[2] + rnd.normal(0, loose)
            timed.append((max(0, at), m, held * self.beat, int(np.clip(loud * 127 * rnd.uniform(0.93, 1.05), 8, 127))))
        y = play(instrument, timed, self.LEAD + self.n / SR + self.TAIL, swell and (lambda t: swell((t - self.LEAD) / self.beat)))
        y = y * np.array([[min(1, 1 - pan)], [min(1, 1 + pan)]]) * gain
        folded = np.zeros((2, self.n))
        start = -round(self.LEAD * SR)
        idx = 0
        while idx < y.shape[1]:
            at = (start + idx) % self.n
            size = min(self.n - at, y.shape[1] - idx)
            folded[:, at:at + size] += y[:, idx:idx + size]
            idx += size
        self.dry += folded
        self.wet += folded * room

    def tune(self, bar, text, loud=0.7, up=0, legato=1.0):
        """text: a bar between bars, notes as name:length in half beats; r is a rest. Returns notes for `part`."""
        out = []
        for k, line in enumerate(text.split('|')):
            beat = 0
            for word in line.split():
                name, long = word.split(':')
                long = float(long) / 2
                if name != 'r':
                    out.append(((bar + k) * self.beats + beat, midi(name) + up, long * legato, loud * (1.08 if beat == 0 else 0.96 if beat % 1 else 1)))
                beat += long
            assert abs(beat - self.beats) < 1e-6, (line, beat)
        return out

    def hits(self, bars, beats, note, loud):
        return [(bar * self.beats + b, note, 0.5, loud * (1 if i == 0 else 0.9)) for bar in bars for i, b in enumerate(beats)]

    def mix(self, seconds=2.1, dull=5200):
        """Adds a stone hall, which also wraps round."""
        t = np.arange(int(seconds * 1.6 * SR)) / SR
        spectrum = np.zeros((2, self.n // 2 + 1), complex)
        f = np.fft.rfftfreq(self.n, 1 / SR)
        for side in (0, 1): # each ear hears its own echoes; high notes die away sooner
            hall = np.zeros(self.n)
            for lo, hi, decay in ((90, 500, 1.0), (500, 2000, 0.85), (2000, dull * 1.6, 0.5)):
                noise = np.zeros(self.n)
                noise[:len(t)] = rnd.normal(0, 1, len(t)) * np.exp(-6.9 * t / (seconds * decay)) * np.clip((t - 0.018) * 90, 0, 1)
                band = np.fft.rfft(noise) * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
                hall += np.fft.irfft(band, self.n)
            hall /= np.sqrt((hall ** 2).sum())
            spectrum[side] = np.fft.rfft(hall)
        out = np.fft.rfft(self.dry) + np.fft.rfft(self.wet) * spectrum
        out *= 1 / (1 + (38 / np.maximum(f, 1)) ** 6) # nothing useful below
        out *= 1 + 0.9 / (1 + (2200 / np.maximum(f, 1)) ** 2) # air for small speakers
        return np.fft.irfft(out, self.n)


# ---- the battle: a stern march in D minor, 32 bars: horns, strings, full chorus, then a lone recorder and the build back ----
A = ['Dm', 'F', 'Bb', 'Dm', 'Dm', 'Gm', 'A', 'Dm']
B = ['Dm', 'F', 'Bb', 'C', 'Gm', 'Dm', 'A', 'A']
C = ['F', 'C', 'Dm', 'Bb', 'F', 'C', 'Gm', 'A']
D = ['Dm', 'G', 'Dm', 'C', 'Dm', 'G', 'Bb', 'A']
HORN_TUNE = 'D4:3 A3:1 D4:2 E4:2 | F4:3 E4:1 C4:4 | Bb3:3 D4:1 F4:2 G4:2 | A4:6 r:2 | D4:3 C4:1 A3:2 D4:2 | Bb4:3 A4:1 G4:2 F4:2 | G4:3 F4:1 E4:2 C#4:2 | D4:6 r:2'
STRING_TUNE = 'D5:3 A4:1 D5:2 E5:2 | F5:3 E5:1 F5:2 A5:2 | F5:3 D5:1 Bb5:4 | G5:3 A5:1 G5:2 E5:2 | D5:2 G5:2 Bb5:3 A5:1 | A5:4 F5:2 D5:2 | E5:3 F5:1 G5:2 E5:2 | C#5:6 r:2'
STRING_LOW = 'F4:4 D4:4 | C4:8 | D4:4 F4:4 | E4:8 | G4:4 D4:4 | F4:8 | E4:4 C#4:4 | A3:8'
CHORUS_TUNE = 'A4:3 Bb4:1 C5:4 | G4:3 A4:1 G4:2 E4:2 | F4:3 G4:1 A4:2 D5:2 | D5:3 C5:1 Bb4:4 | C5:3 D5:1 F5:4 | E5:3 D5:1 C5:2 G4:2 | Bb4:3 A4:1 G4:2 Bb4:2 | A4:6 r:2'
RECORDER_TUNE = 'D5:2 F5:1 E5:1 D5:2 A4:2 | B4:2 D5:1 B4:1 G4:4 | A4:1 B4:1 C5:1 D5:1 E5:2 F5:2 | E5:3 D5:1 C5:4 | D5:2 F5:1 G5:1 A5:2 F5:2 | G5:2 F5:1 D5:1 B4:4 | D5:2 F5:2 Bb4:2 D5:2 | C#5:2 E5:2 A4:4'


def battle():
    p, rush = Piece(32, 4, 108), Piece(32, 4, 108)
    chords = A + B + C + D
    gallop = ((0, .3, 1), (.5, .2, .62), (.75, .2, .7), (1, .3, .85), (1.5, .3, .7), (2, .3, .95), (2.5, .2, .62), (2.75, .2, .7), (3, .3, .85), (3.5, .3, .75))
    low, deep, pad, harp, choir, fast, stabs = [], [], [], [], [], [], []
    for bar, chord in enumerate(chords):
        at, part = bar * 4, bar // 8
        if part < 3 or bar >= 28: # the riding figure in the low strings
            for i, (b, held, loud) in enumerate(gallop):
                note = root(chord, 3) - (12 if root(chord, 3) > 57 else 0)
                low.append((at + b, note + (7 if i in (4, 9) else 0), held, 0.8 * loud))
                if i in (0, 3, 5, 8):
                    deep.append((at + b, note - 12 if note - 12 >= 28 else note, 0.4, 0.75 * loud))
        else:
            deep.append((at, root(chord, 2), 3.9, 0.5))
        if part:
            pad += [(at, m, 3.95, 0.55 if part != 2 else 0.75) for m in voicing(chord, 55)]
        if part == 2:
            choir += [(at, m, 3.95, 0.75) for m in voicing(chord, 60)]
        if part == 3 and bar < 30: # harp and guitar roll through the chord
            v = voicing(chord, 50)
            harp += [(at + i / 2, v[k % 3] + 12 * (k // 3), 1.5, 0.6 if i % 4 else 0.75) for i, k in enumerate((0, 1, 2, 3, 4, 3, 2, 1))]
        v = voicing(chord, 62)
        fast += [(at + i / 4, v[(0, 1, 2, 1)[i % 4]] if i % 8 < 6 else v[2], 0.2, 0.85 if i % 4 == 0 else 0.55) for i in range(16)]
        stabs += [(at + b, m, 0.35, loud) for b, loud in (((0, .85), (1.5, .7), (3, .7)) if bar % 2 == 0 else ((0, .85), (2.5, .75))) for m in voicing(chord, 53)]
    full, verse = range(16, 24), list(range(0, 16))
    p.part(CELLI_FAST, low, 1.0, 0.25, 0.25)
    p.part(BASSES_FAST, deep, 0.9, 0.3, 0.2)
    p.part(VIOLAS, pad, 0.6, 0.15, 0.5)
    p.part(CHOIR, choir, 0.55, 0, 0.7)
    p.part(HARP, harp, 1.0, -0.35, 0.5)
    p.part(GUITAR, [n for n in harp if n[0] % 1 == 0], 0.6, 0.35, 0.4)
    p.part(HORNS, p.tune(0, HORN_TUNE, 0.82) + p.tune(8, STRING_LOW, 0.55) + p.tune(16, CHORUS_TUNE, 0.92, -12), 1.05, -0.25, 0.55)
    p.part(VIOLINS, p.tune(8, STRING_TUNE, 0.85) + p.tune(16, CHORUS_TUNE, 0.8, 12), 0.95, -0.3, 0.5)
    p.part(CELLI, p.tune(8, STRING_LOW, 0.7, -12), 0.6, 0.3, 0.4)
    p.part(TRUMPET, p.tune(16, CHORUS_TUNE, 0.7), 0.5, 0.1, 0.6)
    p.part(RECORDER, p.tune(24, RECORDER_TUNE, 0.75, 0, 0.96), 0.75, 0.05, 0.6)
    p.part(OBOE, p.tune(28, '|'.join(RECORDER_TUNE.split('|')[4:]), 0.5, -12), 0.4, 0.3, 0.6)
    drums = p.hits(verse + list(full), (0, 1.5, 2), 45, 0.8) + p.hits(verse + list(full), (0.75, 3, 3.5), 50, 0.5) + p.hits((7, 15, 23), (3.25, 3.75), 50, 0.65)
    drums += p.hits(range(24, 30), (0,), 45, 0.4) + p.hits(range(30, 32), (0, 1, 2, 3), 45, 0.65)
    p.part(TAIKO, drums, 0.95, 0.05, 0.35)
    p.part(BASS_DRUM, p.hits([0, 4, 8, 12] + list(full), (0,), 40, 0.8), 0.7, 0, 0.45)
    rolls = [(b, root(c, 2) + (12 if root(c, 2) < 40 else 0), 0.2, 0.3 + 0.55 * k / 32) for bar, c in ((15, 'A'), (31, 'A')) for k, b in enumerate(bar * 4 + np.arange(32) / 8)]
    p.part(TIMPANI, rolls + [(bar * 4 + b, root(chords[bar], 2) + (12 if root(chords[bar], 2) < 40 else 0), 1, 0.8) for bar in full for b in (0, 2.5, 3)] + [(0, 38, 2, 0.8)], 0.8, 0.2, 0.45)
    p.part(KIT, [(b, 49, 4, 0.6) for b in (0, 64)] + [(b, 57, 4, 0.4) for b in (32, 80)], 0.4, -0.1, 0.5)
    # the extra layer
    rush.part(VIOLINS_FAST, fast, 0.85, -0.3, 0.3)
    rush.part(HORNS, stabs, 0.75, -0.1, 0.45)
    rush.part(TROMBONE, [(b, m - 12, h, v) for b, m, h, v in stabs], 0.5, 0.25, 0.4)
    everywhere = range(32)
    rush.part(SNARES, [(bar * 4 + i / 4, 38, 0.2, 0.75 if i in (4, 12) else 0.5 if i in (0, 6, 8, 14, 15) else 0.25) for bar in everywhere for i in range(16)], 0.38, 0.1, 0.3)
    rush.part(TAIKO, rush.hits(everywhere, (0, 0.5, 1.25, 2, 2.75, 3.25), 52, 0.7), 0.7, -0.15, 0.3)
    return p.mix(), rush.mix()


# ---- the menu: an unhurried waltz in G for guitar, harp, recorder and strings ----
WALTZ = ['G', 'D', 'Em', 'C', 'G', 'D', 'C', 'D', 'Em', 'Bm', 'C', 'G', 'Am', 'D', 'G', 'D']
WALTZ_TUNE = 'B4:2 D5:2 G5:2 | F#5:3 E5:1 D5:2 | E5:2 G5:2 B5:2 | A5:3 G5:1 E5:2 | D5:2 G5:2 B5:2 | A5:3 B5:1 A5:2 | G5:2 E5:2 C5:2 | D5:6 | ' \
             'B5:3 A5:1 G5:2 | F#5:2 D5:2 B4:2 | C5:2 E5:2 G5:2 | D5:4 B4:2 | C5:2 E5:2 A5:2 | G5:2 F#5:2 A5:2 | G5:6 | A4:2 D5:4'
WALTZ_LOW = 'G3:6 | A3:4 F#3:2 | G3:6 | E3:4 G3:2 | B3:6 | D4:4 A3:2 | E3:4 G3:2 | F#3:6 | E3:4 G3:2 | F#3:6 | G3:4 E3:2 | B3:6 | A3:4 C4:2 | A3:4 F#3:2 | G3:6 | F#3:6'


def menu():
    p = Piece(32, 3, 92)
    guitar, harp, pad, bass = [], [], [], []
    for bar, chord in enumerate(WALTZ * 2):
        at, again, v = bar * 3, bar >= 16, voicing(chord, 55)
        guitar += [(at, root(chord, 3) - (12 if root(chord, 3) > 52 else 0), 2.8, 0.62)] + [(at + 0.5 + i / 2, v[k], 1.2, 0.42 if i % 2 else 0.5) for i, k in enumerate((0, 1, 2, 1, 2))]
        if again:
            harp += [(at + i / 4, v[i % 3] + 12 * (i // 3), 2, 0.3 + 0.03 * i) for i in range(6)] if bar % 2 == 0 else []
            bass.append((at, root(chord, 2), 1.2, 0.5))
        pad += [(at, m, 2.95, 0.5 if again else 0.38) for m in v]
    p.part(GUITAR, guitar, 1.25, -0.2, 0.4, loose=0.012)
    p.part(HARP, harp, 0.9, 0.35, 0.6)
    p.part((50, 45, 0), bass, 0.8, 0.15, 0.4)
    p.part(VIOLAS, pad, 0.5, 0.25, 0.6)
    p.part(CELLI, p.tune(16, WALTZ_LOW, 0.6), 0.6, 0.3, 0.5)
    p.part(RECORDER, p.tune(0, WALTZ_TUNE, 0.62, 0, 0.96), 0.7, 0.05, 0.65)
    p.part(VIOLINS, p.tune(16, WALTZ_TUNE, 0.62), 0.7, -0.25, 0.6)
    p.part(FLUTE, p.tune(24, '|'.join(WALTZ_TUNE.split('|')[8:]), 0.5, 12), 0.28, 0.2, 0.7)
    return p.mix(2.4)


def save(name, y, gain, rate, mono=False):
    import lameenc
    if mono:
        y = y.mean(0, keepdims=True)
    y = np.tanh(y * gain * 1.05) / 1.05 # rounds off the odd peak
    y = np.concatenate([y, y[:, :int(0.6 * SR)]], 1)
    e = lameenc.Encoder()
    e.set_bit_rate(rate)
    e.set_in_sample_rate(SR)
    e.set_channels(len(y))
    e.set_quality(2)
    data = e.encode((y.T * 32000).astype(np.int16).tobytes()) + e.flush()
    with open(os.path.join(HERE, name + '.mp3'), 'wb') as f:
        f.write(data)
    print(name, 'loop', round(y.shape[1] / SR - 0.6, 5), 's', len(data) // 1000, 'KB', 'peak', round(float(np.abs(y).max()), 2), 'rms', round(float(np.sqrt((y ** 2).mean())), 3), flush=True)


if __name__ == '__main__':
    want = sys.argv[1:] or ['battle', 'menu']
    if 'battle' in want:
        base, rush = battle()
        loud = 0.17 / np.sqrt((base ** 2).mean())
        save('battle', base, loud, 112)
        save('battle-rush', rush, 0.1 / np.sqrt((rush ** 2).mean()), 64, mono=True)
    if 'menu' in want:
        tune = menu()
        save('menu', tune, 0.13 / np.sqrt((tune ** 2).mean()), 96)
