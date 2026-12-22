"""Composes and renders the original workout songs for Punch (music/*.mp3).
Every tune, beat and sound here is our own: written as notes below and made with simple synthesis, no samples.

  tools/.venv/Scripts/python tools/make_music.py            all songs
  tools/.venv/Scripts/python tools/make_music.py sky-jump   one song

Each file: a click at MARK seconds (the game finds it to line up mp3 players that add silence), the loop starts at BEAT0, and loops after `bars` bars.
"""
import sys, json, pathlib
from functools import lru_cache
import numpy as np, soundfile as sf

SR, MARK, BEAT0 = 24000, .2, .5
ROOT = pathlib.Path(__file__).resolve().parent.parent / "music"
rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR


def band(x, lo=0, hi=1e9, soft=.25):
    """Keeps lo..hi Hz, with soft edges."""
    F = np.fft.rfft(x, len(x) * 2); f = np.fft.rfftfreq(len(x) * 2, 1 / SR) + 1e-6
    F *= 1 / (1 + (lo / f) ** (2 / soft * .5)) if lo else 1
    F *= 1 / (1 + (f / hi) ** (2 / soft * .5))
    return np.fft.irfft(F)[:len(x)]


# ---------- Instruments (all return a mono array) ----------
@lru_cache(None)
def synth(m, dur, cut=3000, close=0.0, detune=(0,), a=.004, r=.06, odd=False, vib=0, pw=1.0):
    """Stacked harmonics: like a saw (or square, odd=True) through a filter that starts at `cut` Hz and closes at speed `close`."""
    t = T(dur + r * 3); out = np.zeros(len(t)); f0 = hz(m)
    for i, c in enumerate(detune):
        f = f0 * 2 ** (c / 1200); ph = 2 * np.pi * (f * t + (vib * .0012 * f * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t * 4) if vib else 0)) + i * 2.1
        cutoff = cut * np.exp(-t * close) + 220
        for k in range(1, max(2, int(min(cut * 2.6, SR * .46) / f)) + 1):
            if odd and k % 2 == 0: continue
            out += np.sin(ph * k + i * k) / k ** pw / (1 + (f * k / cutoff) ** 4)
    env = np.minimum(1, t / a) * np.where(t < dur, 1, np.exp(-(t - dur) / r))
    return out * env / len(detune) ** .6

@lru_cache(None)
def bell(m, dur=.9, ratio=3.5, idx=2.2):
    t = T(dur); f = hz(m); return np.sin(2 * np.pi * f * t + idx * np.exp(-t * 9) * np.sin(2 * np.pi * f * ratio * t)) * np.exp(-t * 5 / dur) * np.minimum(1, t * 800)

@lru_cache(None)
def marimba(m, dur=.5):
    t = T(dur); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .45 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26) + .16 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)) * np.minimum(1, t * 900)

@lru_cache(None)
def sub(m, dur, slide=0):
    """808-style bass."""
    t = T(dur + .12); f = hz(m) * (1 + 1.1 * np.exp(-t * 55)) * 2 ** (slide / 12 * np.clip((t - dur * .5) / (dur * .3), 0, 1)); return np.tanh(1.9 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * .9 / dur) * np.where(t < dur, 1, np.exp(-(t - dur) * 40)) * np.minimum(1, t * 600)

@lru_cache(None)
def kick(kind="dance"):
    p = dict(dance=(48, 190, 34, 7.5, .42), deep=(44, 130, 26, 6, .5), stomp=(58, 150, 30, 10, .4))[kind]; t = T(p[4])
    x = np.sin(2 * np.pi * np.cumsum(p[0] + p[1] * np.exp(-t * p[2])) / SR) * np.exp(-t * p[3]); x += .35 * band(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 260)
    if kind == "stomp": x += .5 * band(rng.standard_normal(len(t)), 90, 700) * np.exp(-t * 17)
    return np.tanh(x * 1.6)

@lru_cache(None)
def clap(big=False):
    t = T(.34 if big else .24); n = band(rng.standard_normal(len(t)), 900, 6500); e = sum(np.where(t > d, np.exp(-(t - d) * (150 if i < 3 else (13 if big else 20))), 0) for i, d in enumerate([0, .011, .022, .031])); return n * e * .8

@lru_cache(None)
def snare():
    t = T(.26); return np.tanh((np.sin(2 * np.pi * (185 + 90 * np.exp(-t * 60)) * t) * np.exp(-t * 20) * .8 + band(rng.standard_normal(len(t)), 700, 9000) * np.exp(-t * 15) * .75) * 1.3)

@lru_cache(None)
def hat(d=.04): t = T(d * 4); return band(rng.standard_normal(len(t)), 6000, 11500) * np.exp(-t / d * 1.4) * .7

@lru_cache(None)
def shaker(): t = T(.09); return band(rng.standard_normal(len(t)), 4000, 10000) * np.sin(np.pi * np.minimum(1, t / .09)) ** 2 * .5

@lru_cache(None)
def tom(m): t = T(.35); f = hz(m); return np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.exp(-t * 28))) / SR) * np.exp(-t * 9)

@lru_cache(None)
def crash(): t = T(1.9); return band(rng.standard_normal(len(t)), 3000, 11500) * np.exp(-t * 2.4) * .5

@lru_cache(None)
def riser(d): t = T(d); n = rng.standard_normal(len(t)); k = t / d; return (band(n, 500, 2500) * (1 - k) + band(n, 2500, 11000) * k) * k ** 2 * .55

@lru_cache(None)
def hey(m=57):
    """A crowd shouting "hey!": several buzzing voices through mouth-shaped filters."""
    t = T(.34); x = np.zeros(len(t))
    for i in range(9):
        f = hz(m + rng.uniform(-3, 3)) * (1 + .12 * np.exp(-t * 14) - .1 * t); ph = 2 * np.pi * np.cumsum(f) / SR + rng.uniform(0, 6); x += sum(np.sin(ph * k) / k ** .6 for k in range(1, 22))
    x += rng.standard_normal(len(t)) * 5; y = band(x, 420, 760, .4) + .8 * band(x, 1650, 2300, .4) + .35 * band(x, 2500, 3300, .4); return y / np.abs(y).max() * np.minimum(1, t * 60) * np.exp(-np.maximum(0, t - .12) * 14)

def guitar(ms, dur):
    """Crunchy power chord."""
    x = sum(synth(m, dur, 2600, .8, (-7, 6), .003, .03) for m in ms); return band(np.tanh(x * 1.9), 90, 4200) * .8

def brass(ms, dur): return sum(synth(m, dur, 2900, 3.2, (-8, 0, 7), .022, .05) for m in ms)


# ---------- Mixing ----------
class Song:
    def __init__(s, bpm, bars, swing=0):
        s.bpm, s.bars, s.swing = bpm, bars, swing; s.step = 60 / bpm / 4; s.N = round(bars * 16 * s.step * SR); s.bus = {}; s.kicks = []

    def put(s, bus, x, step, vol=1.0):
        """Adds a sound at a step (16 per bar). Sounds that ring past the end wrap to the start, so the loop has no seam."""
        b = s.bus.setdefault(bus, np.zeros(s.N)); late = s.swing * s.step if int(step) % 2 and step == int(step) else 0; i = int(round((step * s.step + late) * SR)) % s.N; k = 0
        while k < len(x): n = min(len(x) - k, s.N - i); b[i:i + n] += x[k:k + n] * vol; k += n; i = 0

    def kick(s, step, vol=1.0, kind="dance"): s.put("drums", kick(kind), step, vol); s.kicks.append(step)

    def pump(s, depth=.65, rel=.2):
        """The "breathing" of dance music: everything else gets quieter for a moment on each kick."""
        e = np.ones(s.N); d = T(rel); shape = 1 - depth * (1 - d / rel) ** 1.6
        for k in s.kicks: i = int(round(k * s.step * SR)) % s.N; j = (np.arange(len(d)) + i) % s.N; e[j] = np.minimum(e[j], shape)
        return e

    def echo(s, x, steps=3, fb=.36, n=4): return sum(np.roll(x, int(round(steps * s.step * SR)) * i) * fb ** i for i in range(1, n))

    def room(s, x, size=1.3, tone=5200):
        t = T(size); ir = band(rng.standard_normal(len(t)), 250, tone) * np.exp(-t * 5.2 / size); ir /= np.sqrt((ir ** 2).sum()); k = np.zeros(s.N); k[:len(ir)] = ir; return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(k), s.N)

    def mix(s, plan):
        """plan: bus -> (volume, room, echo, pumped)."""
        out = np.zeros(s.N); wet = np.zeros(s.N); p = s.pump()
        for name, (vol, rm, ec, pumped) in plan.items():
            x = s.bus.get(name)
            if x is None: continue
            x = x / max(1e-9, np.abs(x).max()) * vol
            if ec: x = x + s.echo(x) * ec
            if pumped: x = x * p
            out += x; wet += x * rm
        out += s.room(wet) * .8; out = band(out, 32, 11500); out /= np.percentile(np.abs(out), 99.6); g = 1.0
        for _ in range(12): y = np.tanh(out * g) * .85; g *= .2 / np.sqrt((y ** 2).mean())  # every song equally loud (-14 dB)
        return y


def write(id, s, y):
    head = np.zeros(round(BEAT0 * SR)); c = round(MARK * SR); head[c:c + 40] = .9 * np.sign(np.sin(np.arange(40) * .8)); pre = round(.12 * SR); head[-pre:] = y[-pre:] * np.linspace(0, 1, pre)
    ROOT.mkdir(exist_ok=True); full = np.concatenate([head, y, y[:round(.4 * SR)]]).astype("float32"); sf.write(ROOT / f"{id}.mp3", full, SR, format="MP3", bitrate_mode="VARIABLE", compression_level=.42)
    rms = np.sqrt((y ** 2).mean()); print(f"{id}: {len(full) / SR:.1f}s bpm {s.bpm} bars {s.bars} rms {20 * np.log10(rms):.1f} dB peak {np.abs(y).max():.2f} {(ROOT / f'{id}.mp3').stat().st_size // 1024} KB", flush=True)


def chord(root, kind="m"): return [root + i for i in dict(m=(0, 3, 7), M=(0, 4, 7), m7=(0, 3, 7, 10), M7=(0, 4, 7, 11), s=(0, 5, 7), d7=(0, 4, 7, 10), m9=(0, 3, 10, 14))[kind]]


# ---------- The songs: 32 bars each = groove, hook, break, big hook ----------
def sky_jump():
    """Dance, 124: steady kick, big shimmering chords, a jumping melody."""
    s = Song(124, 32); prog = [(57, "m"), (53, "M"), (60, "M"), (55, "s")]; low = [45, 41, 36, 43]
    hook = [(0, 2, 76), (3, 2, 79), (6, 2, 81), (10, 1, 79), (12, 3, 76), (16, 2, 77), (19, 2, 81), (22, 3, 84), (28, 2, 81), (30, 2, 79), (32, 2, 79), (35, 2, 76), (38, 2, 72), (42, 1, 74), (44, 3, 76), (48, 3, 74), (52, 2, 71), (54, 2, 74), (56, 2, 79), (58, 5, 79)]
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); (r, k), l = prog[b % 4], low[b % 4]; brk = q == 2 and b % 8 < 6
        for i in range(4):
            if not brk or i == 0: s.kick(B + i * 4)
            s.put("hats", hat(.06), B + i * 4 + 2, 1 if not brk else .5)
            if i % 2 and not brk: s.put("drums", clap(), B + i * 4, .75)
        for i in range(16): s.put("hats", shaker(), B + i, .55 if i % 4 else .25)
        if b % 8 == 7:
            for i in range(8): s.put("drums", snare(), B + 8 + i, .25 + .07 * i)
        if b % 8 == 0: s.put("fx", crash(), B)
        if b % 8 == 6: s.put("fx", riser(32 * s.step), B, 1)
        for i in range(8): s.put("bass", synth(l + (12 if i % 2 else 0), s.step * 1.6, 900, 5, (-4, 5)), B + i * 2, 1 if i % 2 else .55)
        ch = chord(r, k) + [r + 12]
        if full:
            for st, ln in [(0, 3), (3, 3), (6, 4), (11, 2), (14, 2)]:
                for m in ch: s.put("chords", synth(m + 12, s.step * ln * .92, 5200 if q == 3 else 3800, 1.5, (-19, -11, -4, 5, 12, 20)), B + st)
        else:
            for m in ch: s.put("pad", synth(m, s.step * 15.5, 1500 if not brk else 700 + 260 * (b % 8), 0, (-9, 0, 9), .08, .2), B)
            for i in range(16): s.put("pluck", synth(ch[[0, 2, 1, 3, 2, 1, 3, 2][i % 8]] + 12, s.step * .7, 3400, 14, (-5, 5)), B + i, .9 if i % 4 == 0 else .6)
    for q in (1, 3, 2):
        for rep in (0, 1):
            for st, ln, m in hook:
                x = q * 128 + rep * 64 + st
                if q == 2: s.put("bells", bell(m, .8), x, .9)
                else: s.put("lead", synth(m, s.step * ln * .9, 4600, 2.2, (-8, 0, 8), vib=1), x); (q == 3) and s.put("bells", bell(m + 12, .6), x, .8)
    return s, s.mix(dict(drums=(.95, .05, 0, 0), hats=(.16, .03, 0, 0), bass=(.5, 0, 0, 1), chords=(.5, .35, 0, 1), pad=(.3, .4, 0, 1), pluck=(.26, .3, .5, 1), lead=(.42, .3, .5, 1), bells=(.24, .4, .6, 0), fx=(.24, .3, 0, 0)))

def stadium():
    """Rock stomp, 100: stomps, claps, crunchy guitar and a shouting crowd."""
    s = Song(100, 32); riff = [(0, 3, 40), (3, 1, 43), (4, 2, 45), (8, 3, 40), (12, 2, 47), (14, 2, 45)]; riff2 = [(0, 3, 40), (3, 1, 43), (4, 2, 45), (8, 2, 48), (10, 2, 47), (12, 4, 43)]
    lead = [(0, 4, 64), (4, 2, 67), (6, 4, 69), (12, 2, 71), (14, 2, 69), (16, 6, 67), (24, 2, 64), (26, 2, 62), (28, 4, 64), (32, 4, 71), (36, 2, 74), (38, 4, 76), (44, 2, 74), (46, 2, 71), (48, 4, 69), (52, 2, 71), (54, 2, 69), (56, 8, 67)]
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4
        for st, v in [(0, 1), (6, .8), (8, .95)] + ([(3, .5)] if b % 2 else []): s.kick(B + st, v, "stomp")
        for st in (4, 12): s.put("claps", clap(True), B + st); s.put("drums", snare(), B + st, 0 if brk else .55)
        if b % 4 == 3: [s.put("drums", tom(m), B + 12 + i, .8) for i, m in enumerate((50, 50, 45, 41))]
        for i in range(8): s.put("hats", hat(.05 if i % 2 else .03), B + i * 2, 0 if brk else .8)
        if b % 8 == 0: s.put("fx", crash(), B)
        if not brk:
            for st, ln, m in (riff2 if b % 2 else riff): s.put("gtr", guitar((m, m + 7, m + 12), s.step * ln * .86), B + st); s.put("bass", synth(m - 12 if m > 43 else m, s.step * ln * .9, 700, 2, (-3, 3)), B + st)
        else:
            for i in range(8): s.put("bass", synth(40 if b % 2 == 0 else 43, s.step * 1.5, 600, 4), B + i * 2, .8)
        if q in (1, 2, 3) and b % 2: s.put("crowd", hey(), B + 8); s.put("crowd", hey(), B + 12)
        if q == 0 and b % 4 == 3: s.put("crowd", hey(), B + 12)
        if full:
            for m in chord([52, 55, 57, 55][b // 2 % 4], ["m", "M", "s", "s"][b // 2 % 4]): s.put("organ", synth(m + 12, s.step * 15, 1900, 0, (-6, 6), .03, .1, True), B)
    for q in (1, 3):
        for rep in (0, 1):
            for st, ln, m in lead: s.put("lead", synth(m, s.step * ln * .92, 3600, .8, (-9, 0, 9), .012, vib=1), q * 128 + rep * 64 + st); (q == 3) and s.put("lead", synth(m + 12, s.step * ln * .9, 3600, 1, (-6, 6), .012), q * 128 + rep * 64 + st, .5)
    return s, s.mix(dict(drums=(.95, .18, 0, 0), claps=(.55, .3, 0, 0), hats=(.12, .05, 0, 0), bass=(.42, 0, 0, 0), gtr=(.42, .12, 0, 0), organ=(.17, .2, 0, 0), lead=(.36, .25, .35, 0), crowd=(.4, .5, 0, 0), fx=(.22, .3, 0, 0)))

def fresh_kicks():
    """Hip-hop, 96: deep bass, crisp hats, brass hits and a cheeky bell tune."""
    s = Song(96, 32, .16); low = [36, 36, 44, 43]; prog = [(60, "m7"), (60, "m7"), (56, "M7"), (55, "d7")]
    tune = [(0, 2, 79), (2, 1, 75), (4, 2, 72), (7, 1, 74), (8, 3, 75), (14, 2, 74), (16, 2, 72), (19, 1, 70), (20, 4, 72), (28, 1, 67), (30, 2, 70), (32, 2, 75), (34, 1, 72), (36, 2, 68), (39, 1, 72), (40, 4, 75), (46, 2, 77), (48, 2, 79), (51, 1, 77), (52, 2, 74), (54, 2, 71), (56, 6, 67)]
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; (r, k), l = prog[b % 4], low[b % 4]
        for st, v in [(0, 1), (7, .7), (10, .95)] + ([(3, .6)] if b % 2 else []): s.kick(B + st, v if not brk or st == 0 else .4, "deep")
        for st in (4, 12): s.put("snare", snare(), B + st); s.put("snare", clap(), B + st, .8)
        if b % 4 == 3: s.put("snare", snare(), B + 15, .4)
        for i in range(16):
            if not brk: s.put("hats", hat(.03 if i % 4 != 2 else .09), B + i, (1 if i % 2 == 0 else .5))
        if b % 4 == 1 and not brk: [s.put("hats", hat(.02), B + 14 + i / 3, .8) for i in range(6)]
        for st, ln, up, sl in [(0, 5, 0, 0), (7, 2, 0, 0), (10, 4, 0, 0 if b % 4 != 1 else 3)] + ([(14, 2, 12, 0)] if b % 2 else []): s.put("bass", sub(l + up, s.step * ln * .95, sl), B + st, 1 if not brk else .7)
        ch = chord(r, k)
        if full: [s.put("brass", brass(tuple(m for m in ch), s.step * ln), B + st, v) for st, ln, v in ([(0, 2, 1), (3, 1, .8), (6, 3, .9)] if b % 2 == 0 else [(0, 2, 1), (11, 1, .8), (12, 1, .8), (14, 2, 1)])]
        for m in ch: s.put("keys", synth(m, s.step * 7, 1100, 1.2, (-4, 4), .008, .2, True), B); s.put("keys", synth(m, s.step * 5, 1100, 1.6, (-4, 4), .008, .2, True), B + 10, .8)
        if b % 8 == 0: s.put("fx", crash(), B)
        if b % 8 == 7 and not brk: s.put("crowd", hey(55), B + 4); s.put("crowd", hey(55), B + 12)
    for q in (1, 2, 3):
        for rep in (0, 1):
            for st, ln, m in tune: s.put("bells", bell(m, .9, 2, 1.5), q * 128 + rep * 64 + st); (q == 3) and s.put("whistle", synth(m, s.step * ln * .9, 1400, 0, (0,), .02, .06, vib=2), q * 128 + rep * 64 + st)
    return s, s.mix(dict(drums=(.9, .03, 0, 0), snare=(.62, .18, 0, 0), hats=(.17, .03, 0, 0), bass=(.62, 0, 0, 0), brass=(.36, .22, 0, 0), keys=(.2, .25, .3, 1), bells=(.32, .3, .5, 0), whistle=(.2, .3, .4, 0), crowd=(.34, .4, 0, 0), fx=(.18, .3, 0, 0)))

def robo_funk():
    """Electro-funk, 112: bouncy bass, scratchy keys and a robot-voice lead."""
    s = Song(112, 32, .08); prog = [(55, "m7"), (55, "m7"), (60, "d7"), (58, "M7")]; low = [43, 43, 36, 46]
    line = [(0, 1.6, 0), (3, .8, 12), (4, .8, 10), (6, 1.4, 0), (8, .8, 7), (10, 1, 10), (11, .8, 12), (14, 1, 3), (15, .8, 5)]
    tune = [(0, 1, 67), (1, 1, 70), (3, 2, 72), (6, 2, 74), (8, 3, 70), (14, 1, 67), (15, 1, 70), (16, 3, 72), (20, 2, 70), (22, 2, 67), (24, 4, 65), (32, 1, 76), (33, 1, 74), (35, 2, 72), (38, 2, 70), (40, 3, 72), (46, 2, 74), (48, 2, 77), (51, 2, 74), (54, 2, 72), (56, 2, 70), (58, 4, 67)]
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; (r, k), l = prog[b % 4], low[b % 4]
        for i in range(4):
            if not brk or i in (0, 2): s.kick(B + i * 4, .95)
            if i % 2: s.put("drums", snare(), B + i * 4, .6); s.put("drums", clap(), B + i * 4, .55)
        s.put("drums", snare(), B + 10 + (b % 2) * 5, .16)
        for i in range(16): s.put("hats", hat(.025 if i % 4 != 2 else .1), B + i, (.9 if i % 2 == 0 else .6) if not brk else .35)
        for st, ln, up in line: s.put("bass", np.tanh(1.4 * synth(l + up - (12 if l > 44 else 0), s.step * ln, 2100, 13, (-3, 3), .002, .02)), B + st, .95 if st else 1.1)
        ch = chord(r, k)
        for st in ([2, 5, 7, 10, 13] if b % 2 == 0 else [2, 5, 10, 11, 14]): [s.put("clav", synth(m + 12, s.step * .55, 4200, 18, (0,), .001, .015, True), B + st) for m in ch[1:]]
        if full: [s.put("brass", brass(tuple(m + 12 for m in ch[:3]), s.step * ln), B + st) for st, ln in ([(0, 1), (6, 2)] if b % 2 == 0 else [(4, 1), (7, 1), (12, 3)])]
        if b % 8 == 0: s.put("fx", crash(), B)
        if b % 8 == 7: [s.put("drums", tom(m), B + 12 + i, .7) for i, m in enumerate((55, 52, 48, 43))]
        if b % 8 == 6: s.put("fx", riser(32 * s.step), B, .8)
    t = np.arange(s.N) / SR
    for q in (1, 2, 3):
        for rep in (0, 1):
            for st, ln, m in tune: s.put("robot", synth(m, s.step * ln * .9, 5200, 0, (-5, 5), .006, .03, vib=1, pw=.8), q * 128 + rep * 64 + st, .6 if q == 2 else 1)
    x = s.bus["robot"]; w = .5 + .5 * np.sin(2 * np.pi * t / (s.step * 4)); s.bus["robot"] = (band(x, 350, 800, .4) + .8 * band(x, 900, 1300, .4)) * w + (band(x, 250, 450, .4) + .9 * band(x, 1900, 2600, .4)) * (1 - w)  # "ow-ee" mouth shapes
    return s, s.mix(dict(drums=(.95, .06, 0, 0), hats=(.16, .03, 0, 0), bass=(.55, 0, 0, 0), clav=(.24, .1, .25, 0), brass=(.33, .25, 0, 0), robot=(.42, .2, .4, 0), fx=(.2, .3, 0, 0)))

def island():
    """Tropical bounce, 104: wooden drums, marimba and sunshine. The gentlest one."""
    s = Song(104, 32); prog = [(60, "M"), (55, "M"), (57, "m"), (53, "M")]; low = [36, 43, 45, 41]
    tune = [(0, 2, 76), (3, 2, 79), (6, 2, 84), (10, 2, 83), (12, 2, 79), (16, 2, 74), (19, 2, 79), (22, 4, 83), (28, 2, 81), (30, 2, 79), (32, 2, 81), (35, 2, 76), (38, 2, 72), (42, 2, 74), (44, 2, 76), (48, 2, 77), (51, 2, 76), (54, 2, 74), (56, 2, 72), (58, 5, 74)]
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; (r, k), l = prog[b % 4], low[b % 4]
        for i in range(4): (not brk or i % 2 == 0) and s.kick(B + i * 4, .9)
        for st in (3, 6, 11, 14): s.put("drums", snare() if full else clap(), B + st, .5 if st in (3, 11) else .65)
        for i in range(16): s.put("hats", shaker(), B + i, .9 if i % 4 == 2 else .5)
        for st, m in [(1, 64), (4, 60), (7, 64), (9, 67), (12, 60), (15, 64)]: s.put("conga", tom(m), B + st, .7 if not brk else .9)
        for st, ln in ((0, 2.6), (3, 2.6), (6, 2), (10, 1.6), (12, 1.5), (14, 1.5)): s.put("bass", synth(l + (12 if st in (6, 14) else 0), s.step * ln, 620, 3, (0,)), B + st)
        ch = chord(r, k) + [r + 12]
        for i in range(16):
            if i % 8 in (0, 3, 6) or (full and i % 2): s.put("mar", marimba(ch[(i * 3 + b) % 4] + 12), B + i, .8 if i % 8 in (0, 3, 6) else .45)
        if full:
            for st in (0, 3, 6, 8, 11, 14): [s.put("chords", synth(m + 12, s.step * 1.5, 3000, 5, (-10, 0, 10)), B + st) for m in ch[:3]]
        else: [s.put("pad", synth(m, s.step * 15.5, 1100, 0, (-8, 8), .1, .2), B) for m in ch]
        if b % 8 == 0: s.put("fx", crash(), B, .8)
        if b % 4 == 3 and q: s.put("crowd", hey(60), B + 8); s.put("crowd", hey(60), B + 12)
    for q in (1, 2, 3):
        for rep in (0, 1):
            for st, ln, m in tune: s.put("steel", bell(m, .8, 2.01, 1.1) + .5 * bell(m + 12, .8, 1.5, .8), q * 128 + rep * 64 + st); (q == 3) and s.put("lead", synth(m, s.step * ln * .85, 3200, 2, (-7, 7), .01, vib=1), q * 128 + rep * 64 + st)
    return s, s.mix(dict(drums=(.85, .08, 0, 0), hats=(.14, .03, 0, 0), conga=(.26, .15, 0, 0), bass=(.5, 0, 0, 1), mar=(.36, .25, .3, 0), chords=(.26, .3, 0, 1), pad=(.18, .4, 0, 1), steel=(.36, .35, .5, 0), lead=(.22, .3, .4, 0), crowd=(.28, .45, 0, 0), fx=(.14, .3, 0, 0)))


SONGS = {"sky-jump": ("Sky Jump", "🚀", sky_jump), "stadium-stomp": ("Stadium Stomp", "🏟️", stadium), "fresh-kicks": ("Fresh Kicks", "👟", fresh_kicks), "robo-funk": ("Robo Funk", "🤖", robo_funk), "island-bounce": ("Island Bounce", "🏝️", island)}

if __name__ == "__main__":
    for id in sys.argv[1:] or SONGS:
        s, y = SONGS[id][2](); write(id, s, y)
