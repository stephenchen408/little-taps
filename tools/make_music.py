"""Composes and renders the original workout songs for the camera games (music/*.mp3).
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




# ---------- More instruments, for the second set of songs ----------
KEYS = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)

def notes(text, up=0):
    """A tune as text: "c5.3 -.1 f#5.4" is C5 for 3 steps, a rest for 1, F sharp 5 for 4. Gives (step, length, note), like the lists above."""
    st, out = 0, []
    for w in text.split():
        n, ln = w.rsplit(".", 1); ln = int(ln)
        if n != "-": out.append((st, ln, 12 * (int(n[-1]) + 1) + KEYS[n[0]] + n.count("#") - n[1:-1].count("b") + up))
        st += ln
    assert st % 16 == 0, f"tune is {st} steps: {text}"
    return out

def under(m, ch, n=2):
    """The next `n` chord notes below a tune note, for the other players in the section."""
    pcs = {c % 12 for c in ch}; out = []; k = m - 3
    while len(out) < n: (k % 12 in pcs) and out.append(k); k -= 1
    return out

@lru_cache(None)
def pulse(m, dur, duty=.5, a=.002, r=.03, vib=0, fade=0.0, top=8000):
    """The square-ish sound of old game consoles."""
    t = T(dur + r * 3); f = hz(m); ph = 2 * np.pi * f * t + (vib * .25 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t * 5) * f / 100 if vib else 0)
    x = sum(np.sin(np.pi * k * duty) / k * np.cos(ph * k) / (1 + (f * k / top) ** 4) for k in range(1, max(2, int(min(SR * .46, top * 1.6) / f)) + 1)); return x * np.minimum(1, t / a) * np.exp(-t * fade) * np.where(t < dur, 1, np.exp(-(t - dur) / r))

@lru_cache(None)
def tri(m, dur):
    """Soft, round game-console bass."""
    t = T(dur + .04); f = hz(m); return sum((-1) ** (k // 2) * np.sin(2 * np.pi * f * k * t) / k ** 2 for k in range(1, 16, 2)) * np.minimum(1, t * 500) * np.where(t < dur, 1, np.exp(-(t - dur) * 120))

@lru_cache(None)
def horn(m, dur, bright=4.0, fall=False, seed=0):
    """Three brass players: the louder they blow, the brighter it gets (FM), with a small scoop up into each note."""
    d = dur + (.16 if fall else .05); t = T(d + .06); out = np.zeros(len(t)); e = np.minimum(1, t / .018) * (.72 + .28 * np.exp(-t * 9)) * np.where(t < dur, 1, np.exp(-(t - dur) * (9 if fall else 45)))
    for i, c in enumerate((-7, 1, 8)):
        f = hz(m) * 2 ** ((c - 90 * np.exp(-t * 55) - (900 * np.clip(t - dur, 0, 1) / .16 if fall else 0)) / 1200) * (1 + .0045 * np.sin(2 * np.pi * (5.2 + i * .3) * t + i) * np.clip((t - .18) * 5, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR + i * 1.7; out += np.sin(ph + bright * e * np.sin(ph + .3 * i))
    return out * e / 3

@lru_cache(None)
def strings(m, dur, short=True):
    """A bowed string section: many slightly different saws. Short = bouncing bows."""
    t = T(dur + (.07 if short else .3)); f = hz(m); out = np.zeros(len(t)); q = np.random.default_rng(m)
    for i in range(6):
        g = f * 2 ** (q.uniform(-13, 13) / 1200); ph = 2 * np.pi * g * t + (0 if short else .0035 * g / 5.5 * np.sin(2 * np.pi * (5.2 + .2 * i) * t + i)) + q.uniform(0, 6)
        out += sum(np.sin(ph * k) / k * (1 / (1 + (g * k / 3800) ** 4)) for k in range(1, int(min(6500, SR * .45) / g) + 1))
    n = band(q.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 60) * 1.2; a = .012 if short else .09
    return (out / 2.4 + n) * np.minimum(1, t / a) * np.where(t < dur, np.exp(-t * (7 if short else 0)), np.exp(-(t - dur) * (45 if short else 9)) * (np.exp(-dur * 7) if short else 1))

@lru_cache(None)
def choir(m, dur):
    """Singers on "aah"."""
    t = T(dur + .35); x = np.zeros(len(t)); q = np.random.default_rng(m + 100); f = hz(m)
    for i in range(7): g = f * 2 ** (q.uniform(-16, 16) / 1200); ph = 2 * np.pi * g * t + .005 * g / 5 * np.sin(2 * np.pi * q.uniform(4.6, 5.8) * t + i) * np.minimum(1, t * 2) + q.uniform(0, 6); x += sum(np.sin(ph * k) / k ** .8 for k in range(1, int(4200 / g) + 1))
    y = band(x, 560, 900, .4) + .55 * band(x, 1000, 1350, .4) + .2 * band(x, 2500, 3100, .4) + .35 * band(x, 0, 500); return y / np.abs(y).max() * np.minimum(1, t / .11) * np.where(t < dur, 1, np.exp(-(t - dur) * 8))

@lru_cache(None)
def taiko(m=40):
    """Big war drum."""
    t = T(.8); f = hz(m); return np.tanh(1.5 * (np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t * 32))) / SR) * np.exp(-t * 5.5) + .5 * band(rng.standard_normal(len(t)), 150, 1800) * np.exp(-t * 38) + .25 * np.sin(2 * np.pi * f * 1.6 * t) * np.exp(-t * 12)))

@lru_cache(None)
def gated():
    """The huge 1980s snare that stops suddenly."""
    t = T(.3); x = snare(); y = band(rng.standard_normal(len(t)), 350, 7000) * np.where(t < .19, .55 * np.exp(-t * 3), .55 * np.exp(-.57) * np.exp(-(t - .19) * 90)); y[:len(x)] += x; return y

@lru_cache(None)
def blip(short=True):
    """Game-console noise drum."""
    d = .05 if short else .16; t = T(d); n = np.repeat(rng.choice([-1.0, 1.0], len(t) // (2 if short else 4) + 1), 2 if short else 4)[:len(t)]; return band(n, 300, 9000) * np.exp(-t * (70 if short else 22)) * .6

@lru_cache(None)
def wah(m, dur):
    """Scratchy funk guitar note through a wah pedal."""
    x = synth(m, dur, 5200, 6, (-3, 3), .002, .015); t = np.arange(len(x)) / SR; w = np.minimum(1, t / max(.05, dur)); return band(x, 500, 1100, .4) * (1 - w) + band(x, 1300, 2600, .4) * w * 1.4


# ---------- The second set of songs (2026-12-23), a bit faster, for running too ----------
def pixel_quest():
    """Video-game adventure, 140: beeping arpeggios, a round bass and a heroic tune."""
    s = Song(140, 32); up = -5; a, h, w = [("e4", "m"), ("e4", "m"), ("c4", "M"), ("d4", "M")], [("g4", "M"), ("d4", "M"), ("e4", "m"), ("c4", "M"), ("g4", "M"), ("d4", "M"), ("c4", "M"), ("d4", "M")], [("a3", "m"), ("e4", "m"), ("a3", "m"), ("b3", "M"), ("c4", "M"), ("c4", "M"), ("d4", "M"), ("d4", "M")]
    prog = a + a + h + w + h; riff = "e5.2 -.1 e5.1 g5.2 e5.2 b5.4 a5.2 g5.2 e5.2 -.1 e5.1 g5.2 a5.2 g5.2 e5.2 d5.4 c5.2 -.1 c5.1 e5.2 g5.2 c6.4 b5.2 g5.2 a5.2 -.1 a5.1 b5.2 a5.2 f#5.2 d5.2 e5.2 f#5.2 "
    hook = "g5.3 b5.3 d6.4 b5.2 g5.2 a5.2 a5.3 f#5.3 d5.4 f#5.2 a5.2 b5.2 g5.3 e5.3 b5.4 a5.2 g5.2 f#5.2 e5.3 g5.3 c6.6 b5.2 a5.2 b5.3 d6.3 g6.4 d6.2 b5.2 g5.2 a5.3 d6.3 f#6.4 e6.2 d6.2 a5.2 c6.3 e6.3 g6.4 e6.2 c6.2 b5.2 a5.2 b5.2 c6.2 d6.2 f#6.4 d6.4"
    cave = "c6.4 b5.4 a5.4 e5.4 b5.4 a5.4 g5.4 e5.4 a5.4 c6.4 e6.4 d6.2 c6.2 b5.4 a5.4 f#5.4 d#5.4 e5.4 g5.4 c6.4 e6.4 g6.4 e6.4 c6.4 e6.4 d6.4 a5.4 d6.4 f#6.4 a6.4 f#6.4 d6.8"
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; r = notes(prog[b][0] + ".16", up)[0][2]; ch = chord(r, prog[b][1]); l = r - 24 if r > 57 else r - 12
        for i in range(4): (not brk or i % 2 == 0) and s.kick(B + i * 4, .95); (i % 2 and not brk) and (s.put("snare", snare(), B + i * 4), s.put("snare", blip(False), B + i * 4, .8))
        if full: s.kick(B + 6, .6); s.kick(B + 14, .5) if b % 2 else None
        for i in range(16): s.put("hats", blip(), B + i, (.9 if i % 4 == 2 else .45) if not brk else .25)
        if q == 2 and b % 8 >= 6: [s.put("snare", snare(), B + i, .2 + .035 * (i + 16 * (b % 2))) for i in range(0, 16, 2 if b % 8 == 6 else 1)]
        elif b % 8 == 7: [s.put("snare", snare(), B + 12 + i, .45 + .12 * i) for i in range(4)]
        if b % 8 == 0: s.put("fx", crash(), B)
        for i in range(8): s.put("bass", tri(l + (12 if i % 4 == 3 else 7 if i % 8 == 6 else 0), s.step * 1.7), B + i * 2)
        ar = ch + [r + 12]
        for i in range(16): s.put("arp", pulse(ar[(i * (3 if full else 1)) % 4] + (12 if full else 0), s.step * .8, .125, fade=9), B + i, 1 if i % 4 == 0 else .7)
        if full: [s.put("pad", pulse(m, s.step * 3.4, .25, fade=3, top=4000), B + st) for st in (0, 6, 12) for m in ch]
    for st, ln, m in notes(riff * 2, up): s.put("lead", pulse(m, s.step * ln * .85, .25, vib=1, fade=1.5), st)
    for q in (1, 3):
        for st, ln, m in notes(hook, up):
            x = q * 128 + st; c = chord(notes(prog[q * 8 + st // 16][0] + ".16", up)[0][2], prog[q * 8 + st // 16][1]); s.put("lead", pulse(m, s.step * ln * .9, .5 if q == 3 else .25, vib=1, fade=1), x); s.put("echoes", pulse(m, s.step * ln * .7, .125, fade=3), x + 3, .5)
            if q == 3: s.put("harm", pulse(under(m, c, 1)[0], s.step * ln * .9, .25, vib=1, fade=1), x)
    for st, ln, m in notes(cave, up): s.put("bells", bell(m, .9, 2, 1.2), 256 + st); s.put("harm", pulse(m, s.step * ln * .5, .125, fade=6), 256 + st, .6)
    return s, s.mix(dict(drums=(.78, .04, 0, 0), snare=(.8, .1, 0, 0), hats=(.19, .03, 0, 0), bass=(.46, 0, 0, 1), arp=(.21, .12, .2, 1), pad=(.2, .15, 0, 1), lead=(.38, .16, .22, 0), harm=(.2, .15, .1, 0), echoes=(.09, .3, 0, 0), bells=(.32, .35, .5, 0), fx=(.2, .3, 0, 0)))

def night_race():
    """1980s neon car chase, 128: rolling bass, huge snare, wide chords and a singing synth."""
    s = Song(128, 32); a, h, w = [(57, "m"), (55, "M"), (53, "M"), (55, "M")], [(53, "M"), (55, "M"), (57, "m"), (57, "m"), (53, "M"), (55, "M"), (60, "M"), (52, "M")], [(50, "m"), (57, "m"), (53, "M"), (52, "M")]; prog = a + a + h + w + w + h
    hook = "c6.6 b5.2 a5.6 g5.2 b5.6 a5.2 g5.4 d5.4 e5.3 a5.3 c6.6 b5.2 a5.2 a5.12 -.2 a5.1 b5.1 c6.6 b5.2 a5.4 c6.4 d6.6 c6.2 b5.4 g5.4 e6.6 d6.2 c6.4 g5.4 b5.4 g#5.4 e5.4 b5.4"
    far = "f5.8 a5.8 e5.12 -.4 a5.8 c6.8 b5.12 -.4 d6.8 a5.8 c6.8 e6.8 f6.6 e6.2 c6.8 b5.4 e6.4 g#6.8"
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; r, k = prog[b]; ch = chord(r, k); l = r - 24 if r > 52 else r - 12
        for i in range(4):
            if not brk or i in (0, 2): s.kick(B + i * 4)
            if i % 2 and not (brk and b % 8 < 2): s.put("snare", gated(), B + i * 4, 1 if not brk else .7)
        for i in range(16): s.put("hats", hat(.03 if i % 4 != 2 else .11), B + i, (.95 if i % 4 == 2 else .5) if not brk else .3)
        for i in range(16): s.put("bass", synth(l + (12 if i % 8 in (3, 6) else 0), s.step * .85, 1500 if full else 1000 + (60 * b if q == 0 else 0), 9, (-6, 6), .002, .02), B + i, .55 if i % 4 == 0 else 1)
        for m in ch + [r + 12]: s.put("pad", synth(m, s.step * 15.6, 2300 if full else 1300, 0, (-14, -5, 5, 14), .05, .2), B)
        for i in range(16):
            m = (ch + [r + 12, r + 12 + ch[1] - r, r + 12])[[0, 1, 2, 3, 4, 3, 2, 1][i % 8]] + 12
            if not full or q == 3: s.put("arp", synth(m, s.step * .7, 3600, 12, (-4, 4), .002, .02), B + i, 1 if i % 4 == 0 else .7)
        if full: [s.put("stab", synth(m + 12, s.step * 1.5, 5200, 6, (-15, -5, 5, 15)), B + st) for st in (0, 3, 6, 11, 14) for m in ch]
        if b % 8 == 7: [s.put("toms", tom(m), B + 8 + i, .9) for i, m in ((0, 57), (1, 57), (2, 53), (3, 53), (4, 50), (5, 50), (6, 45), (7, 45))]
        if b % 8 == 0: s.put("fx", crash(), B)
        if b % 8 == 6: s.put("fx", riser(32 * s.step), B, .9)
    for q in (1, 3):
        for st, ln, m in notes(hook):
            s.put("lead", synth(m, s.step * ln * .95, 4200, .5, (-10, 0, 10), .012, .08, vib=.3), q * 128 + st); (q == 3) and s.put("lead", synth(m - 12, s.step * ln * .95, 3200, .5, (-8, 8), .012, .08, vib=.3), q * 128 + st, .7)
    for st, ln, m in notes(far): s.put("bells", bell(m, 1.2, 1.0, 1.6), 256 + st); s.put("lead", synth(m, s.step * ln * .95, 2000, 0, (-8, 8), .04, .12, vib=.3), 256 + st, .55)
    return s, s.mix(dict(drums=(.8, .03, 0, 0), snare=(.8, .2, 0, 0), hats=(.2, .03, 0, 0), bass=(.52, 0, 0, 1), pad=(.3, .35, 0, 1), arp=(.2, .2, .4, 1), stab=(.28, .25, .15, 1), lead=(.4, .35, .45, 0), bells=(.2, .4, .5, 0), toms=(.45, .3, 0, 0), fx=(.24, .3, 0, 0)))

def brass_blast():
    """Funky street band, 120: trumpets and trombones calling and answering, scratchy guitar, hand claps."""
    s = Song(120, 32, .1); prog = [(50, "d7"), (50, "d7"), (55, "d7"), (50, "d7"), (55, "d7"), (50, "d7"), (57, "d7"), (57, "d7")]
    hook = "d5.1 -.1 d5.1 f5.1 f#5.2 a5.4 -.2 a5.1 b5.1 a5.2 c6.2 a5.1 -.1 f#5.2 a5.2 d5.4 -.4 g5.1 -.1 g5.1 a5.1 b5.2 d6.4 -.2 d6.1 e6.1 d6.2 c6.2 a5.1 -.1 f5.1 f#5.1 d5.2 d5.2 -.2 a5.1 -.1 d6.2 f5.2 g5.2 b5.2 d6.6 b5.2 g5.2 a5.2 f#5.2 d5.2 a5.6 b5.2 a5.2 e5.2 -.1 e5.1 g5.2 e5.2 a5.2 -.1 g5.1 a5.2 c#6.2 c#6.2 -.1 e6.1 c#6.2 a5.2 a5.1 -.1 a5.1 -.1 a5.1 -.1 a5.2"
    low = "d3.3 d3.1 f3.2 f#3.2 a3.4 -.4 c4.2 a3.2 f#3.2 a3.2 d3.4 -.4 g3.3 g3.1 a3.2 b3.2 d4.4 -.4 c4.2 a3.2 f3.1 f#3.1 d3.2 d3.4 -.4 "
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; r, k = prog[b % (4 if q == 2 else 8)]; ch = chord(r, k); l = r - 12
        for st, v in [(0, 1), (8, .95)] + ([(10, .7)] if not brk else []) + ([(6, .6)] if b % 2 and not brk else []): s.kick(B + st, v)
        for st in (4, 12): s.put("snare", snare(), B + st); s.put("claps", clap(full), B + st)
        for st in (7, 9, 15): (not brk) and s.put("snare", snare(), B + st, .16)
        for i in range(16): s.put("hats", hat(.03 if i != 14 else .12) if i % 2 == 0 else shaker(), B + i, .9 if i % 4 == 0 else .7)
        for i in range(4): brk and s.put("cow", marimba(79 if i % 2 == 0 else 76, .25), B + i * 4 + (2 if i == 3 else 0), .8)
        for st, ln, up in ([(0, 2, 0), (3, 1, 0), (4, 1.5, 12), (6, 1.5, 10), (8, 1.5, 0), (10, 1.5, 7), (12, 1, 9), (13, 1, 10), (14, 1.6, 12)] if b % 2 == 0 else [(0, 2, 0), (3, 1, 0), (6, 1.5, 7), (8, 1.5, 0), (11, 1, 3), (12, 1.6, 4), (14, 1.6, 7)]): s.put("bass", np.tanh(1.5 * synth(l + up - (12 if l > 42 else 0), s.step * ln * .9, 1500, 9, (-2, 2), .003, .02)), B + st, 1 if st else 1.1)
        for st, v in ((2, .8), (3, .5), (6, 1), (7, .5), (10, .9), (11, .5), (14, 1), (15, .6)): [s.put("gtr", wah(m + 12, s.step * (.9 if v > .7 else .4)), B + st, v) for m in ch[1:]]
        if full: [s.put("organ", synth(m + 12, s.step * 15, 1700, 0, (-6, 6), .02, .08, True), B) for m in ch]
        if q == 0 and b % 2: [s.put("horns", horn(m + 12, s.step * ln, 3.6, fall=ln > 2), B + st, .8) for st, ln in ((8, 1), (10, 1), (12, 3)) for m in ch[1:]]
        if b % 8 == 0: s.put("fx", crash(), B)
        if b % 8 == 7: [s.put("snare", snare(), B + 12 + i, .5 + .12 * i) for i in range(4)]
        if (b % 4 == 3 and q) or brk: s.put("crowd", hey(57), B + 4); s.put("crowd", hey(57), B + 12)
    for q in (1, 3):
        for st, ln, m in notes(hook):
            x, ch = q * 128 + st, chord(*prog[st // 16]); s.put("horns", horn(m, s.step * ln * .88, 4.6, fall=ln >= 4), x)
            for j, n in enumerate(under(m, ch)): s.put("horns", horn(n, s.step * ln * .88, 3.8, fall=ln >= 4), x, .7)
            s.put("bones", horn(m - 12 if q == 3 else m - 24, s.step * ln * .88, 3.2), x)
    for st, ln, m in notes(low + low): s.put("bones", horn(m, s.step * ln * .88, 3.4, fall=ln >= 4), 256 + st); (st >= 64) and s.put("horns", horn(m + 24, s.step * ln * .88, 4.2, fall=ln >= 4), 256 + st, .9)
    return s, s.mix(dict(drums=(.85, .05, 0, 0), snare=(.74, .14, 0, 0), claps=(.3, .2, 0, 0), hats=(.17, .03, 0, 0), cow=(.14, .1, 0, 0), bass=(.56, 0, 0, 0), gtr=(.2, .08, 0, 0), organ=(.12, .15, 0, 1), horns=(.5, .22, .06, 0), bones=(.26, .15, 0, 0), crowd=(.32, .4, 0, 0), fx=(.18, .3, 0, 0)))

def dragon_chase():
    """Movie adventure, 136: racing strings, war drums, big horns and a choir."""
    s = Song(136, 32); a, h = [(50, "m"), (50, "m"), (46, "M"), (48, "M")], [(50, "m"), (46, "M"), (48, "M"), (50, "m"), (55, "m"), (46, "M"), (57, "s"), (57, "M")]; prog = a + a + h + h + h
    hook = "d5.6 e5.2 f5.6 e5.2 d5.4 bb4.4 f5.8 g5.6 f5.2 e5.4 c5.4 d5.10 a4.2 d5.2 e5.2 g5.6 a5.2 bb5.6 a5.2 bb5.4 a5.4 f5.4 d5.4 e5.4 a5.4 d6.6 e6.2 c#6.12 -.4"
    sky = "a5.8 d6.8 f6.8 d6.8 e6.8 g6.8 f6.12 -.4 d6.8 g6.8 f6.8 d6.8 e6.8 a6.8 a6.12 -.4"
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; r, k = prog[b]; ch = chord(r, k); l = r - 12 if r < 56 else r - 24
        for i in range(4): (not brk or i == 0) and s.kick(B + i * 4, .95, "deep" if brk else "dance")
        for st, v in [(0, 1), (3, .7), (6, .8), (8, 1), (11, .7), (14, .8)] if b % 2 == 0 else [(0, 1), (3, .7), (6, .8), (8, 1), (10, .7), (12, .9), (14, .8), (15, .6)]: s.put("taiko", taiko(38 if st % 8 == 0 else 45), B + st, v)
        for st in (4, 12): (not brk) and (s.put("snare", snare(), B + st), s.put("snare", clap(True), B + st, .7))
        for i in range(16): s.put("hats", shaker(), B + i, .8 if i % 4 == 2 else .4)
        if b % 8 == 7: [s.put("snare", snare(), B + i, .15 + .05 * i) for i in range(16)]
        if b % 8 == 0: s.put("fx", crash(), B)
        if b % 8 == 6: s.put("fx", riser(32 * s.step), B, .8)
        run = [r + 12, r + 12, ch[1] + 12, r + 12, ch[2] + 12, r + 12, ch[1] + 12, r + 12] if b % 2 == 0 else [r + 12, ch[1] + 12, ch[2] + 12, r + 24, ch[2] + 12, ch[1] + 12, r + 12, ch[2]]
        for i in range(16): s.put("strings", strings(run[i % 8] + (12 if q == 3 and i % 2 == 0 else 0), s.step * .7), B + i, 1 if i % 4 == 0 else .65)
        for i in range(8): s.put("low", strings(l, s.step * 1.3), B + i * 2, 1 if i % 4 in (0, 3) else .7); s.put("bass", synth(l - (12 if l > 40 else 0), s.step * 1.7, 700, 4, (-5, 5)), B + i * 2)
        if full or q == 2: [s.put("choir", choir(m + 12, s.step * 15), B) for m in ch]
        if q == 0 and b % 4 == 3: [s.put("horns", horn(m + (12 if m < 52 else 0), s.step * ln, 3.4), B + st) for st, ln in ((0, 3), (6, 2), (8, 6)) for m in ch]
        if brk and b % 2: s.put("crowd", hey(52), B + 8); s.put("crowd", hey(52), B + 12)
    for q in (1, 3):
        for st, ln, m in notes(hook):
            x = q * 128 + st; s.put("horns", horn(m, s.step * ln * .95, 3.6), x); s.put("horns", horn(m - 12, s.step * ln * .95, 3.0), x, .8); s.put("horns", horn(under(m, chord(*prog[q * 8 + st // 16]), 1)[0], s.step * ln * .95, 3.0), x, .55)
    for q in (2, 3):
        for st, ln, m in notes(sky): s.put("violins", strings(m, s.step * ln * .97, False), q * 128 + st, 1 if q == 3 else .8)
    return s, s.mix(dict(drums=(.75, .05, 0, 0), taiko=(.6, .3, 0, 0), snare=(.7, .25, 0, 0), hats=(.15, .05, 0, 0), strings=(.42, .25, 0, 0), low=(.32, .15, 0, 0), bass=(.4, 0, 0, 1), choir=(.28, .4, 0, 0), horns=(.5, .35, .08, 0), violins=(.2, .4, 0, 0), crowd=(.3, .5, 0, 0), fx=(.22, .3, 0, 0)))

def turbo():
    """Light drum and bass, 150: quick rolling drums, a growling bass and bright bouncing chords. The fastest one."""
    s = Song(150, 40); prog = [(53, "m"), (53, "m"), (49, "M7"), (51, "M")]; low = [29, 29, 25, 27]
    hook = "c6.3 ab5.3 f5.2 g5.3 ab5.3 c6.2 bb5.3 ab5.3 g5.2 f5.6 -.2 ab5.3 f5.3 db5.2 eb5.3 f5.3 ab5.2 g5.3 ab5.3 bb5.2 c6.3 eb6.3 bb5.2 c6.3 ab5.3 f5.2 g5.3 ab5.3 c6.2 eb6.3 c6.3 bb5.2 ab5.6 -.2 f6.3 eb6.3 db6.2 c6.3 ab5.3 f5.2 eb5.2 f5.2 g5.2 ab5.2 bb5.4 c6.4"
    for b in range(40):
        q, B = b // 8, b * 16; full = q in (1, 2, 4); brk = q == 3 and b % 8 < 6; (r, k), l = prog[b % 4], low[b % 4]; ch = chord(r, k)
        for st, v in ([(0, 1), (10, .95)] + ([(8, .5)] if b % 2 == 0 else [(6, .6)]) if not brk else [(0, 1), (8, .8)]): s.kick(B + st, v)
        for st in (4, 12): s.put("snare", snare(), B + st, 1 if not brk else .6); (not brk) and s.put("snare", clap(), B + st, .5)
        for st, v in ((7, .22), (9, .25), (15, .2 if b % 2 else .35)): (not brk) and s.put("snare", snare(), B + st, v)
        for i in range(16): s.put("hats", hat(.025) if i % 2 == 0 else shaker(), B + i, (1 if i % 4 == 2 else .7) if not brk else .4)
        if full: [s.put("ride", hat(.16), B + i * 4 + 2, .6) for i in range(4)]
        if b % 8 == 7: [s.put("snare", snare(), B + 8 + i, .25 + .08 * i) for i in range(8)]
        if b % 8 == 0: s.put("fx", crash(), B)
        if b % 8 == 6: s.put("fx", riser(32 * s.step), B, 1)
        for st, ln, up in ([(0, 6, 0), (6, 4, 0), (10, 5, 12)] if b % 2 == 0 else [(0, 3, 0), (3, 3, 12), (6, 4, 0), (10, 3, 7), (13, 3, 10)]):
            s.put("bass", sub(l + up + (12 if l + up < 28 else 0), s.step * ln * .95), B + st, .9)
            if not brk: x = synth(l + up + 12, s.step * ln * .95, 1500, 0, (-17, 0, 15), .004, .02); t = np.arange(len(x)) / SR; g = .5 + .5 * np.sin(2 * np.pi * t / (s.step * 3) - 1.2); s.put("growl", band(x, 60, 420) * (1 - g) + band(x, 60, 1500) * g, B + st)
        top = ch[:3] + [r + 12]
        for st in ((0, 3, 6, 10, 13) if full else (0, 6, 12)): [s.put("chords", synth(m + 12, s.step * (1.6 if full else 3), 4600 if full else 2200, 5, (-16, -6, 6, 16)), B + st) for m in top]
        if not full: [s.put("pad", synth(m, s.step * 15.6, 1300 if q == 0 else 900 + 220 * (b % 8), 0, (-9, 9), .06, .2), B) for m in top]
        for i in range(16): s.put("pluck", synth(top[(i * 3) % 4] + 24, s.step * .6, 4200, 16, (-4, 4)), B + i, .9 if i % 3 == 0 else .5)
    for q in (1, 2, 4):
        for st, ln, m in notes(hook):
            if q != 2: s.put("lead", synth(m, s.step * ln * .85, 4800, 2.5, (-9, 0, 9), .004, .04, vib=.3), q * 128 + st)
            if q != 1: s.put("bells", bell(m + (0 if q == 2 else 12), .7), q * 128 + st, .9); (q == 2) and s.put("lead", synth(m - 12, s.step * ln * .85, 3000, 2.5, (-9, 9), .004, .04, vib=.3), q * 128 + st, .7)
    for st, ln, m in notes(hook)[::2]: s.put("bells", bell(m, 1.1), 384 + st, .8)
    return s, s.mix(dict(drums=(.9, .03, 0, 0), snare=(.85, .12, 0, 0), hats=(.19, .03, 0, 0), ride=(.07, .05, 0, 0), bass=(.45, 0, 0, 1), growl=(.24, .03, 0, 1), chords=(.36, .3, .1, 1), pad=(.24, .4, 0, 1), pluck=(.13, .25, .4, 1), lead=(.36, .28, .4, 0), bells=(.24, .35, .5, 0), fx=(.22, .3, 0, 0)))

def jungle_run():
    """Animal chase through the jungle, 132: hand drums, cow bells, kalimba and call-and-answer shouts."""
    s = Song(132, 32); prog = [(57, "m7"), (57, "m7"), (62, "m7"), (55, "M")]; low = [45, 45, 38, 43]
    hook = "e5.2 g5.2 a5.3 a5.1 -.2 g5.2 e5.2 d5.2 e5.3 e5.1 -.2 d5.2 c5.2 d5.2 a4.4 d5.2 f5.2 a5.3 a5.1 -.2 c6.2 a5.2 g5.2 g5.3 b5.3 d6.4 b5.2 g5.2 a5.2 e5.2 g5.2 a5.3 a5.1 -.2 c6.2 a5.2 g5.2 e6.3 e6.1 -.2 d6.2 c6.2 d6.2 a5.4 d6.2 c6.2 a5.3 f5.1 -.2 a5.2 c6.2 d6.2 b5.3 g5.3 d5.4 e5.2 g5.2 b5.2"
    for b in range(32):
        q, B = b // 8, b * 16; full = q in (1, 3); brk = q == 2 and b % 8 < 4; (r, k), l = prog[b % 4], low[b % 4]; ch = chord(r, k)
        for i in range(4): (not brk or i % 2 == 0) and s.kick(B + i * 4, .95)
        for st in (4, 12): s.put("snare", clap(True), B + st); s.put("snare", snare(), B + st, .7 if not brk else .3)
        for st, m, v in [(0, 57, .6), (2, 64, .9), (3, 64, .6), (5, 60, .7), (6, 57, .9), (8, 57, .5), (10, 64, 1), (11, 60, .7), (13, 64, .7), (14, 57, .9), (15, 60, .6)]: s.put("conga", tom(m), B + st, v)
        for st, m in ((0, 86), (3, 86), (6, 81), (8, 81), (10, 86), (12, 81), (14, 81)) if b % 2 == 0 else ((0, 86), (2, 86), (4, 81), (7, 81), (10, 86), (12, 81)): s.put("cow", bell(m, .22, 1.48, 1.4), B + st, .9 if st % 4 == 0 else .7)
        for i in range(16): s.put("hats", shaker(), B + i, 1 if i % 4 == 2 else .55 if i % 2 == 0 else .4)
        for st, ln, up in ((0, 2.5, 0), (3, 2.5, 0), (6, 1.6, 7), (8, 1.6, 0), (11, 2, 10 if k == "m7" else 9), (14, 1.6, 12)): s.put("bass", synth(l + up, s.step * ln * .9, 800, 4, (-2, 2)), B + st)
        ks = [r + 12, ch[1] + 12, ch[2] + 12, r + 24]
        for i in range(16): (i % 8 in (0, 2, 3, 5, 6)) and s.put("kalimba", marimba(ks[(i * 5 + b) % 4] + 12, .4), B + i, .9 if i % 8 == 0 else .65)
        if full: [s.put("chords", synth(m + 12, s.step * 1.2, 3200, 6, (-9, 0, 9)), B + st) for st in (2, 6, 10, 14) for m in ch[:3]]
        if q in (1, 2, 3) and b % 2: s.put("crowd", hey(60), B + 6); s.put("crowd", hey(55), B + 12)
        if b % 8 == 0: s.put("fx", crash(), B, .9)
        if b % 8 == 7: [s.put("taiko", taiko(m), B + 8 + i, .6 + .05 * i) for i, m in enumerate((50, 50, 47, 47, 45, 45, 40, 40))]
        if brk: [s.put("taiko", taiko(m), B + st, .8) for st, m in ((0, 40), (3, 45), (6, 45), (8, 40), (11, 45), (14, 47))]
    for q in (1, 3):
        for st, ln, m in notes(hook):
            s.put("flute", synth(m + 12 if q == 3 else m, s.step * ln * .85, 1500, 0, (0, 5), .02, .05, vib=.3, pw=1.6), q * 128 + st); s.put("mar", marimba(m, .5) + .4 * bell(m, .5, 2.01, .8), q * 128 + st)
            if q == 3: s.put("mar", marimba(under(m, chord(*prog[st // 16 % 4]), 1)[0], .5), q * 128 + st, .7)
    for st, ln, m in notes(hook): (st >= 64) and s.put("mar", marimba(m, .5), 256 + st)
    return s, s.mix(dict(drums=(.78, .06, 0, 0), snare=(.72, .18, 0, 0), conga=(.42, .15, 0, 0), cow=(.13, .12, 0, 0), hats=(.2, .03, 0, 0), taiko=(.5, .25, 0, 0), bass=(.52, 0, 0, 1), kalimba=(.3, .25, .3, 0), chords=(.18, .2, 0, 1), flute=(.24, .35, .35, 0), mar=(.4, .25, .25, 0), crowd=(.32, .45, 0, 0), fx=(.16, .3, 0, 0)))


SONGS = {"sky-jump": ("Sky Jump", "🚀", sky_jump), "stadium-stomp": ("Stadium Stomp", "🏟️", stadium), "fresh-kicks": ("Fresh Kicks", "👟", fresh_kicks), "robo-funk": ("Robo Funk", "🤖", robo_funk), "island-bounce": ("Island Bounce", "🏝️", island),
         "pixel-quest": ("Pixel Quest", "👾", pixel_quest), "night-race": ("Night Race", "🏎️", night_race), "brass-blast": ("Brass Blast", "🎺", brass_blast), "dragon-chase": ("Dragon Chase", "🐉", dragon_chase), "turbo": ("Turbo", "⚡", turbo), "jungle-run": ("Jungle Run", "🐒", jungle_run)}

if __name__ == "__main__":
    for id in sys.argv[1:] or SONGS:
        s, y = SONGS[id][2](); write(id, s, y)
