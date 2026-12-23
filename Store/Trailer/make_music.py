# Makes the trailer's music: an original goofy, high-BPM polka (oom-pah tuba, kazoo tune, clap/hat/woodblock drums,
# slide whistles and boings), timed to the 42 s cut so the "ta-da" lands on the title card (bar 26).
# Usage: uv run --no-project --with numpy python -I make_music.py <out.wav>
import sys, wave
import numpy as np

SR = 44100
TOTAL = 42.0
CARD_AT = 42.0 - 4.8                 # the title card starts here (make_trailer.py)
BARS_BEFORE_CARD = 26
BAR = CARD_AT / BARS_BEFORE_CARD     # ~1.43 s a bar = ~168 BPM
BEAT = BAR / 4
out = np.zeros(int(SR * (TOTAL + 1)))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(t, sig, gain=1.0):
    i = int(t * SR)
    j = min(len(out), i + len(sig))
    if j > i:
        out[i:j] += sig[: j - i] * gain


def env(n, a=0.005, rel=0.04):
    e = np.ones(n)
    na, nr = int(a * SR), int(rel * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr and nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def tt(d):
    return np.arange(int(d * SR)) / SR


def tuba(f, d):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sign(np.sin(2 * np.pi * f * t))
    return s * env(len(t), 0.01, 0.05) * np.exp(-t * 3)


def stab(fs, d):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(6 * np.pi * f * t) for f in fs) / len(fs)
    return s * np.exp(-t * 14) * env(len(t), 0.002, 0.02)


def kazoo(f, d):
    t = tt(d)
    vib = 1 + 0.018 * np.sin(2 * np.pi * 6.5 * t) * np.clip(t * 6, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    buzz = np.tanh(3 * np.sin(ph) + 0.8 * np.sin(2 * ph) + 0.5 * saw)
    y = np.zeros_like(buzz)                      # a soft one-pole lowpass: nasal, not harsh
    a = 0.35
    acc = 0.0
    for k in range(len(buzz)):
        acc += a * (buzz[k] - acc)
        y[k] = acc
    return y * env(len(t), 0.015, 0.03)


def kick():
    t = tt(0.16)
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)


rng = np.random.default_rng(7)


def clap():
    t = tt(0.12)
    n = rng.standard_normal(len(t))
    n = n - np.concatenate([[0], n[:-1]]) * 0.6
    return n * np.exp(-t * 28) * 0.5


def hat():
    t = tt(0.03)
    n = rng.standard_normal(len(t))
    return (n - np.concatenate([[0], n[:-1]])) * np.exp(-t * 120) * 0.25


def woodblock(f=1250):
    t = tt(0.06)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 70)


def whistle(f0, f1, d):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    f = f * (1 + 0.01 * np.sin(2 * np.pi * 7 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.02, 0.05) * 0.6


def boing(d=0.5, f=180):
    t = tt(d)
    fr = f * (1 + 0.5 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5)) * (1 + t)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6) * env(len(t), 0.003, 0.05)


N = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def m(name):  # "E5" -> midi
    return 12 * (int(name[-1]) + 1) + N[name[:-1]]


CHORDS = {  # root (low) and the stab notes
    "C": ("C2", ["C4", "E4", "G4"]), "F": ("F2", ["F4", "A4", "C5"]), "G": ("G2", ["G3", "B3", "D4"]),
    "G7": ("G2", ["F4", "G3", "B3", "D4"]), "A7": ("A2", ["C#4", "E4", "G4"]), "D7": ("D2", ["F#4", "A4", "C5"]),
}
A_CH = ["C", "C", "F", "G", "C", "A7", "D7", "G7"]
B_CH = ["F", "F", "C", "C", "D7", "G7", "C", "G7"]
A_MEL = [
    [("E5", .5), ("G5", .5), ("C6", 1), ("B5", .5), ("A5", .5), ("G5", 1)],
    [("E5", .5), ("F5", .5), ("G5", .5), ("E5", .5), ("C5", 1), (None, 1)],
    [("F5", .5), ("A5", .5), ("C6", 1), ("A5", .5), ("F5", .5), ("A5", 1)],
    [("G5", .5), ("F#5", .5), ("G5", .5), ("A5", .5), ("B5", 1), ("D5", 1)],
    [("E5", .5), ("G5", .5), ("C6", 1), ("D6", .5), ("C6", .5), ("G5", 1)],
    [("A5", .5), ("G5", .5), ("E5", .5), ("C#5", .5), ("A4", 1), (None, 1)],
    [("D5", .5), ("F#5", .5), ("A5", .5), ("C6", .5), ("B5", .5), ("A5", .5), ("F#5", 1)],
    [("G5", .5), (None, .5), ("G5", .25), ("G5", .25), (None, .5), ("B4", .5), ("D5", .5), ("F5", 1)],
]
B_MEL = [
    [("A5", 1), ("A5", .5), ("G5", .5), ("F5", 1), ("C5", 1)],
    [("D5", .5), ("E5", .5), ("F5", .5), ("G5", .5), ("A5", 2)],
    [("G5", 1), ("G5", .5), ("F5", .5), ("E5", 1), ("C5", 1)],
    [("E5", .5), ("D5", .5), ("C5", .5), ("D5", .5), ("E5", 2)],
    [("F#5", .5), ("A5", .5), ("D6", 1), ("C6", .5), ("A5", .5), ("F#5", 1)],
    [("G5", .5), ("B5", .5), ("D6", .5), ("F6", .5), ("D6", 1), ("B5", 1)],
    [("C6", .5), ("G5", .5), ("E5", .5), ("G5", .5), ("C6", 1), (None, 1)],
    [(None, 2), ("G5", .25), ("A5", .25), ("B5", .25), ("D6", .25), ("F6", 1)],
]


def bar_t(b):
    return b * BAR


def band(b, chord, drums=True, busy=False):
    t0 = bar_t(b)
    root, stabs = CHORDS[chord]
    r = hz(m(root))
    add(t0, tuba(r, BEAT * 0.9), 0.55)
    add(t0 + 2 * BEAT, tuba(r * 1.5, BEAT * 0.9), 0.5)  # oom (root) ... oom (fifth)
    for k in (1, 3):
        add(t0 + k * BEAT, stab([hz(m(n)) for n in stabs], BEAT * 0.8), 0.3)  # pah
    if drums:
        for k in (0, 2):
            add(t0 + k * BEAT, kick(), 0.6)
        for k in (1, 3):
            add(t0 + k * BEAT, clap(), 0.45)
        for e in range(8):
            add(t0 + e * BEAT / 2, hat(), 0.5 if e % 2 else 0.3)
        if busy:
            for e in (3, 7, 11, 14, 15):
                add(t0 + e * BEAT / 4, woodblock(1250 if e % 2 else 950), 0.18)


def melody(b, notes, gain=0.32, octave=0):
    t = bar_t(b)
    for n, beats in notes:
        d = beats * BEAT
        if n:
            add(t, kazoo(hz(m(n) + octave), d * 0.92), gain)
        t += d


# intro: 2 bars of the band, a slide whistle up into the tune
for b in range(2):
    band(b, "C", drums=(b == 1))
add(bar_t(1) + 2 * BEAT, whistle(500, 1700, 2 * BEAT * 0.95), 0.35)
# A (bars 2-9), B (10-17), A again louder and busier with the tune doubled an octave down (18-25)
for i in range(8):
    band(2 + i, A_CH[i], busy=False)
    melody(2 + i, A_MEL[i])
for i in range(8):
    band(10 + i, B_CH[i], busy=True)
    melody(10 + i, B_MEL[i])
for i in range(8):
    band(18 + i, A_CH[i], busy=True)
    melody(18 + i, A_MEL[i], 0.3)
    melody(18 + i, A_MEL[i], 0.16, -12)
# goofy accents: a boing every 4 bars, slide whistles down at the section turns
for b in (6, 14, 22):
    add(bar_t(b) + 3 * BEAT, boing(0.45, 200), 0.3)
add(bar_t(9) + 2 * BEAT, whistle(1800, 600, 2 * BEAT * 0.9), 0.3)
add(bar_t(17) + 2 * BEAT, whistle(600, 2000, 2 * BEAT * 0.9), 0.3)
# the title card: a "ta-da" run and a big held C chord with a boing, ringing out
t = bar_t(26)
for k, n in enumerate(["C5", "E5", "G5", "C6"]):
    if k < 3:
        add(t + k * 0.07, kazoo(hz(m(n)), 0.25), 0.3)
    else:  # the last note rings out over the card, fading
        last = kazoo(hz(m(n)), 3.6)
        add(t + k * 0.07, last * np.exp(-np.arange(len(last)) / SR * 1.1), 0.3)
add(t, kick(), 0.8)
add(t, clap(), 0.5)
hold = tt(4.6)
chord = sum(np.sin(2 * np.pi * hz(m(n)) * hold) for n in ["C3", "G3", "C4", "E4", "G4"]) / 5
add(t, chord * np.exp(-hold * 0.7), 0.6)
add(t, tuba(hz(m("C2")), 2.0), 0.6)
add(t + 0.35, boing(0.7, 160), 0.35)

y = out[: int(TOTAL * SR)]
y = np.tanh(y * 1.3)                         # glue + keep peaks in
y /= np.max(np.abs(y)) / 0.89
fade = int(0.8 * SR)
y[-fade:] *= np.linspace(1, 0, fade)
y[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
st = np.stack([y, y], axis=1)
pcm = (st * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("bpm %.1f, wrote %s" % (60 / BEAT, sys.argv[1]))
