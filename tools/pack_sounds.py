"""Builds the tower defense sound pack: sfx/td.mp3 (one sprite), sfx/index.json and sfx/CREDITS.md.

Run from the games folder:
    tools/.venv/Scripts/python tools/pack_sounds.py --check

Every clip is a small recipe below: layers cut from openly licensed recordings, pitched, filtered and mixed,
sometimes with a soft layer made here (bells, whooshes, thumps). The source files are downloaded once into
tools/.cache/sfx/packs. Add a number to a name (arrow1, arrow2) to add a variation: the game picks one at random.
"""
import io
import json
import pathlib
import sys
import urllib.parse
import urllib.request
import zipfile

import numpy as np
import soundfile as sf

SR = 24000           # the game's own audio context runs at 24 kHz
MARKER_AT = 0.2      # seconds; a short click the game finds to correct MP3 decoder delay (same as the voice files)
LEAD = 0.5           # first clip starts here
GAP = 0.15           # silence between clips
PEAK = 0.8

here = pathlib.Path(__file__).parent
root = here.parent
cache = here / ".cache" / "sfx" / "packs"
out_dir = root / "sfx"
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- sources
OGA, OGF = "https://opengameart.org/content/", "https://opengameart.org/sites/default/files/"
FL = "https://raw.githubusercontent.com/flareteam/flare-game/master/mods/"
CC0, BYSA, BY = "CC0 1.0", "CC BY-SA 3.0", "CC BY 3.0"
# id: (title, author, license, page, zip url or folder url, file name in it; {} is the clip name)
PACKS = {
    "rpg80": ("80 CC0 RPG SFX", "rubberduck", CC0, OGA + "80-cc0-rpg-sfx", OGF + "80-CC0-RPG-SFX_0.zip", "{}.ogg"),
    "crea": ("80 CC0 creature SFX", "rubberduck", CC0, OGA + "80-cc0-creature-sfx", OGF + "80-CC0-creature-SFX_0.zip", "{}.ogg"),
    "crea2": ("80 CC0 creature SFX #2", "rubberduck", CC0, OGA + "80-cc0-creture-sfx-2", OGF + "80-CC0-creature-sfx-2.zip", "{}.ogg"),
    "sfx1": ("100 CC0 SFX", "rubberduck", CC0, OGA + "100-cc0-sfx", OGF + "100-CC0-SFX_0.zip", "{}.ogg"),
    "sfx2": ("100 CC0 SFX #2", "rubberduck", CC0, OGA + "100-cc0-sfx-2", OGF + "sfx_100_v2.zip", "sfx100v2_{}.ogg"),
    "wood": ("100 CC0 metal and wood SFX", "rubberduck", CC0, OGA + "100-cc0-metal-and-wood-sfx", OGF + "100-CC0-wood-metal-SFX.zip", "{}.ogg"),
    "bang": ("25 CC0 bang / firework SFX", "rubberduck", CC0, OGA + "25-cc0-bang-firework-sfx", OGF + "25-CC0-bang-sfx.zip", "{}.ogg"),
    "wet": ("40 CC0 water / splash / slime SFX", "rubberduck", CC0, OGA + "40-cc0-water-splash-slime-sfx", OGF + "water-splash-slime-sfx.zip", "{}.ogg"),
    "drums": ("52 CC0 Drums and Synths", "fvcalderan", CC0, OGA + "52-cc0-drums-and-synths", OGF + "52_cc0_drums_and_synths_.zip", "{}.ogg"),
    "aval": ("25 sounds from Avalanche minigame", "fvcalderan", CC0, OGA + "25-sounds-from-avalanche-minigame", OGF + "25_sounds_from_avalanche_minigame.zip", "{}.ogg"),
    "adude": ("RPG Sound Pack", "artisticdude", CC0, OGA + "rpg-sound-pack", OGF + "rpg_sound_pack.zip", "{}.wav"),
    "gobs": ("Goblins Sound Pack", "artisticdude", CC0, OGA + "goblins-sound-pack", OGF + "goblins_0.zip", "goblin-{}.wav"),
    "swish": ("Swishes Sound Pack", "artisticdude", CC0, OGA + "swishes-sound-pack", OGF + "swishes.zip", "swish-{}.wav"),
    "kenney": ("50 RPG sound effects", "Kenney (kenney.nl)", CC0, OGA + "50-rpg-sound-effects", OGF + "RPGsounds_Kenney.zip", "{}.ogg"),
    "cure": ("Cure Magic", "someoneman", CC0, OGA + "cure-magic", OGF + "curemagic.zip", "Cure{}.wav"),
    "combat": ("150 Combat Sound Effects (compilation)", "", CC0, OGA + "150-combat-sound-effects", OGF + "150gameeffectsounds.zip", "{}.wav"),
    "tiny": ("Fantasy Sound Effects (Tinysized SFX)", "Vehicle", CC0, OGA + "fantasy-sound-effects-tinysized-sfx", OGF + "tinysized.zip", "{}.wav"),
    "metal": ("Metal Impact Sounds", "BMacZero (Brian MacIntosh)", CC0, OGA + "metal-impact-sounds", OGF, "{}.wav"),
    "magical": ("Magic Spell SFX", "JaggedStone", CC0, OGA + "magic-spell-sfx", OGF, "magical_{}.ogg"),
    "anvil": ("Hammer on anvil", "themightyglider", CC0, OGA + "hammer-on-anvil", OGF, "{}.ogg"),
    "fanfare": ("Classic Fanfare Lick", "fvcalderan", CC0, OGA + "classic-fanfare-lick", OGF, "{}.ogg"),
    "troll": ("Big scary troll sounds", "Darsycho", CC0, OGA + "big-scary-troll-sounds", OGF, "{}.ogg"),
    "deep": ("[CC0] Deep monster roar", "trazzz123", CC0, OGA + "cc0-deep-monster-roar", OGF, "{}.wav"),
    "braam": ("Their Coming (generic horn sound)", "StumpyStrust", CC0, OGA + "their-coming-generic-horn-sound", OGF, "{}.ogg"),
    "warhorn": ("Hunting horn tone", "Alon-De-Lon", CC0, "https://commons.wikimedia.org/wiki/File:Hunting_horn_tone.ogg", "https://upload.wikimedia.org/wikipedia/commons/d/df/", "Hunting_horn_tone.ogg"),
    "flare": ("Flare: Empyrean Campaign", "", BYSA, "https://github.com/flareteam/flare-game", FL + "fantasycore/soundfx/", "{}.ogg"),
    "flarec": ("Flare: Empyrean Campaign", "", BYSA, "https://github.com/flareteam/flare-game", FL + "empyrean_campaign/soundfx/", "{}.ogg"),
}
# Flare's own per-file credits (github.com/flareteam/flare-game/wiki/Credits and its commit notes). The whole game is CC BY-SA 3.0; some parts started out freer.
BM = "Brandon Morris (Augmentality)"
FLARE_BY = {
    "powers/shoot": ("Iwan 'qubodup' Gabovitch", BYSA), "powers/teleport": (BM, BY), "powers/shield": (BM, BY), "powers/quake": (BM, BY), "powers/warcry": (BM, BY),
    "powers/fireball": ("artisticdude", BY), "powers/burn": ("Bart K (OpenGameArt.org)", BYSA), "enemies/minotaur_die": (BM, BY), "enemies/wyvern_phys": (BM, BY),
    "enemies/wyvern_hit": (BM, BY), "enemies/wyvern_ment": (BM, BY), "level_up": (BM, BY), "enemies/antlion_die": ("Ljudbank", CC0), "enemies/skeleton_die": ("Ljudbank", CC0),
    "enemies/skeleton_hit": ("Ljudbank", CC0), "enemies/skeleton_phys": ("Iwan 'qubodup' Gabovitch", CC0), **{"melee_attack" + n: ("Flare contributors, edited by " + BM, BYSA) for n in ("", "_2", "_3")},
    "heartbeat": ("bart, https://opengameart.org/content/heartbeat-sounds", CC0), "environment/falling_rocks": ("adamgryu, https://freesound.org/people/adamgryu/sounds/336023/", CC0),
    "environment/stone_open": ("novino, https://freesound.org/people/novino/sounds/52603/, edited by Justin Jacobs", CC0),
}
# The combat compilation says who made each file in its LICENSES.txt, by the s01..s09 tag in the name.
COMBAT_BY = {"s01": "Cosmo Myzrail Gorynych (CoMiGo's Bleeps and Bloops)", "s02": "Kenney (Impact Sounds)", "s04": "Kenney (Sci-fi Sounds)", "s05": "Kronbits (200 Free SFX)",
             "s06": "lentikula (Basic Spell Impacts)", "s07": "lentikula (Druid Spell Impacts)", "s08": "lentikula (Healing Spell Impacts)"}
used, raw_cache = {}, {}


def fetch(url, to):
    if not to.exists():
        to.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (sfx-pack-builder)"})
        to.write_bytes(urllib.request.urlopen(req, timeout=180).read())
        print("downloaded", url, flush=True)
    return to


def raw(ref):
    """A source file as mono 24 kHz with its leading silence cut. ref is "pack:name"; "combat" names may be a start of the name."""
    if ref in raw_cache: return raw_cache[ref]
    pid, name = ref.split(":", 1)
    title, author, lic, page, url, inner = PACKS[pid]
    member = inner.format(name)
    if url.endswith(".zip"):
        z = zipfile.ZipFile(fetch(url, cache / f"{pid}.zip"))
        base = lambda n: n.rsplit("/", 1)[-1].replace(" ", "_")
        hits = [n for n in z.namelist() if "__MACOSX" not in n and (base(n) == member or (pid == "combat" and base(n).startswith(name + "_")))]
        if len(hits) != 1: sys.exit(f"{ref}: found {hits or 'nothing'}")
        data, member = z.read(hits[0]), hits[0]
    else:
        data = fetch(url + urllib.parse.quote(member), cache / pid / member).read_bytes()
    if pid.startswith("flare"): author, lic = FLARE_BY[name]
    if pid == "combat": author = COMBAT_BY[member[-7:-4]]
    used[ref] = (title, author, lic, page, member)
    a, sr = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    a = a.mean(1)
    a = resample(a, sr / SR)
    pk = np.abs(a).max()
    a = a[max(0, np.where(np.abs(a) > pk * .03)[0][0] - 24):] / pk
    raw_cache[ref] = a
    return a


# ---------------------------------------------------------------- small audio tools
db = lambda g: 10 ** (g / 20)


def resample(a, step):
    """Plays a faster by `step` (also raises the pitch)."""
    if abs(step - 1) < 1e-6: return a.copy()
    n = len(a); pad = 2 ** int(np.ceil(np.log2(n + 2048))); m = int(round(pad / step))
    F = np.fft.rfft(a, pad); k = m // 2 + 1
    F = F[:k] if k <= len(F) else np.pad(F, (0, k - len(F)))
    if k < pad // 2 + 1: w = k // 20; F[-w:] *= np.linspace(1, 0, w)
    return (np.fft.irfft(F, m) * (m / pad))[: int(n / step)]


def filt(a, lp=None, hp=None, order=2):
    n = len(a) + SR // 8; F = np.fft.rfft(a, n); f = np.fft.rfftfreq(n, 1 / SR) + 1e-9
    if lp: F = F / np.sqrt(1 + (f / lp) ** (2 * order))
    if hp: F = F / np.sqrt(1 + (hp / f) ** (2 * order))
    return np.fft.irfft(F, n)[: len(a)]


def fade(a, fi=.002, fo=.03):
    a = a.copy(); i, o = min(len(a), int(SR * fi)), min(len(a), int(SR * fo))
    if i: a[:i] *= np.sin(np.linspace(0, np.pi / 2, i)) ** 2
    if o: a[-o:] *= np.cos(np.linspace(0, np.pi / 2, o)) ** 2
    return a


def S(ref, t=0., d=None, r=1., g=0., at=0., lp=None, hp=None, fi=.002, fo=.05, rev=False):
    """A layer from a recording: from t for d seconds (source time), played r times as fast, g dB, starting at `at`."""
    a = raw(ref); a = a[int(t * SR):]
    if d: a = a[: int(d * SR)]
    if rev: a = a[::-1]
    a = resample(fade(a, fi * r, 0), r)
    if lp or hp: a = filt(a, lp, hp)
    a = fade(a, fi, min(fo, len(a) / SR * .8))
    return at, a / (np.abs(a).max() or 1) * db(g)


def tone(f0, f1=None, d=.3, g=0., at=0., att=.003, curve=3., sat=0., vib=0.):
    """A soft pitched layer made here: a sine gliding from f0 to f1. sat adds warm overtones so small speakers can play it."""
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * ((f1 or f0) / f0) ** (1 - np.exp(-4 * t / d)) * (1 + vib * np.sin(2 * np.pi * 5.2 * t))
    a = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-curve * t / d) * np.minimum(1, t / att)
    if sat: a = np.tanh(a * sat) / np.tanh(sat)
    return at, fade(a, .001, .04) * db(g)


def whoosh(d=.2, f0=2000, f1=800, q=1.2, g=0., at=0., peak=.35):
    """Filtered noise sweeping from f0 to f1: air, arrows, falling things."""
    n = int(d * SR); x = rng.standard_normal(n + 1024); out = np.zeros(n + 1024); w = np.hanning(512)
    f = np.fft.rfftfreq(512, 1 / SR) + 1
    for i in range(0, n + 512, 128):
        c = f0 * (f1 / f0) ** min(1, i / n); H = 1 / np.sqrt(1 + (q * (f / c - c / f)) ** 2) ** 2
        out[i:i + 512] += np.fft.irfft(np.fft.rfft(x[i:i + 512] * w) * H) * w
    t = np.linspace(0, 1, n); env = np.where(t < peak, np.sin(t / peak * np.pi / 2) ** 2, np.cos((t - peak) / (1 - peak) * np.pi / 2) ** 2)
    a = out[256:256 + n] * env
    return at, a / np.abs(a).max() * db(g)


def bells(fs, gap=.07, d=.7, g=-6., at=0.):
    """A little run of glockenspiel notes made here."""
    out = np.zeros(int(SR * (gap * len(fs) + d + .05)))
    for i, f in enumerate(fs):
        t = np.arange(int(d * SR)) / SR
        a = sum(v * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k / d) for m, v, k in ((1, 1, 5), (2.0, .25, 7), (2.76, .18, 12), (5.4, .06, 25)) if f * m < 9000) * np.minimum(1, t / .002)
        p = int(i * gap * SR); out[p:p + len(a)] += fade(a, 0, .05)
    return at, out / np.abs(out).max() * db(g)


def mix(*layers):
    out = np.zeros(int(max(at + len(a) / SR for at, a in layers) * SR) + 2)
    for at, a in layers: p = int(at * SR); out[p:p + len(a)] += a
    return 0., out / np.abs(out).max()


def hall(layer, d=1., wet=.3, lp=3500):
    """A touch of castle-hall echo."""
    at, a = layer; n = int(d * SR); ir = filt(rng.standard_normal(n) * np.exp(-5 * np.arange(n) / n), lp, 200); ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
    m = len(a) + n; out = np.fft.irfft(np.fft.rfft(a, m) * np.fft.rfft(ir, m), m) * wet; out[: len(a)] += a
    return at, fade(out, 0, d * .5)


def weight(a):
    # Roughly what reaches the ear from a tablet speaker: little below 200 Hz, A-weighting above, after the game's own low-pass.
    n = len(a) + SR // 4; f = np.fft.rfftfreq(n, 1 / SR) + 1e-6
    A = (12194 ** 2 * f ** 4) / ((f ** 2 + 20.6 ** 2) * np.sqrt((f ** 2 + 107.7 ** 2) * (f ** 2 + 737.9 ** 2)) * (f ** 2 + 12194 ** 2)) * 1.2589
    return np.fft.irfft(np.fft.rfft(a, n) * A * (f ** 2 / (f ** 2 + 180 ** 2)) / np.sqrt(1 + (f / 5200) ** 4), n)


def loud(a, win=.1, ear=True):
    """Loudness (dB) of the loudest tenth of a second, as the ear hears it or plain."""
    w = (weight(a) if ear else np.pad(a, (0, SR // 8))) ** 2; n = int(SR * win); c = np.cumsum(np.r_[0, w]); return 10 * np.log10(((c[n:] - c[:-n]) / n).max() + 1e-12)


# ---------------------------------------------------------------- recipes
CLIPS = {}


def clip(name, *layers, lvl, cut=1.8, lp=8000, fo=.08, echo=0., dec=0.):
    """lvl: loudness group (below). cut: longest length. dec: dies away faster. Everything gets a gentle low-pass and fade."""
    at, a = mix(*layers)
    if dec: a = a * np.exp(-dec * np.maximum(0, np.arange(len(a)) / SR - .06))
    if echo: at, a = hall((at, a), .9, echo)
    a = filt(a, lp, 45)
    e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same")); on = np.where(e > e.max() * .035)[0]
    a = a[max(0, on[0] - int(.004 * SR)): min(len(a), on[-1] + int(.02 * SR))][: int(cut * SR)]
    a = fade(a, .002, min(fo, len(a) / SR * .6))
    # Soft limiter on lone spikes, so one click doesn't hold the rest of the sound down.
    env = np.sqrt(np.convolve(a ** 2, np.ones(240) / 240, "same")).max() * 3.2; a = np.tanh(a / env) * env if np.abs(a).max() > env else a
    CLIPS[name] = (a / np.abs(a).max() * PEAK, lvl)


LEVEL = {"step": -43, "hit": -39, "shot": -36, "spell": -35, "cannon": -33, "die": -34, "boom": -31, "coin": -33, "ui": -31, "boss": -27.5, "call": -27.5, "fan": -27, "horn": -29}
n4 = dict(C4=262, D4=294, E4=330, G4=392, A4=440, C5=523, D5=587, E5=659, G5=784, A5=880, C6=1047, D6=1175, E6=1319, G6=1568, A6=1760, C7=2093)
N = lambda s: [n4[x] for x in s.split()]
HORN = {185: 0.0, 372: 1.49, 561: 2.97, 762: 4.45}  # where each note starts in the hunting horn recording


def horn(f, d, g=0., at=0., lp=2600, src=None):
    """One real hunting horn note, moved to pitch f."""
    s = src or min(HORN, key=lambda k: abs(np.log(f / k * 1.25))); r = f / s
    return S("warhorn:", t=HORN[s] + .04, d=min(1.05, d * r), r=r, g=g, at=at, lp=lp, fi=.03, fo=min(.35, d * .5))


def wardrum(at=0., g=0., r=1.):
    return mix(S("drums:perc6", r=.5 * r, d=.22, fo=.2), tone(150 * r, 70 * r, .3, -2, sat=2), S("combat:impact_punch_heavy_000", r=.9 * r, g=-3), S("wood:wood_hit_08", r=.8 * r, g=-9))[1] * db(g), at


def wd(at, g=0., r=1.):
    a, t = wardrum(at, g, r); return t, a


def build_clips():
    # ---- Shots
    for i, (r, s) in enumerate([(1.12, 11), (1.26, 12), (1.0, 13), (1.18, 10)]):
        clip(f"arrow{i + 1}", S("flare:powers/shoot", r=r, hp=110), S(f"swish:{s}", r=.8 + .1 * i, g=-5, at=.012), whoosh(.16, 2700, 1200, g=-13, at=.015), lvl="shot", cut=.32)
    for i, rs in enumerate([(1.2, 1.36, 1.1), (1.3, 1.14, 1.24)]):
        clip(f"volley{i + 1}", *[S("flare:powers/shoot", r=r, hp=110, g=-k * 1.5, at=k * .052) for k, r in enumerate(rs)], *[S(f"swish:{10 + k}", r=.85, g=-7, at=.015 + k * .052) for k in range(3)], whoosh(.26, 2500, 1000, g=-12, at=.02), lvl="shot", cut=.45)
    for i, r in enumerate([.78, .86]):
        clip(f"sniper{i + 1}", S("flare:powers/shoot", r=r, hp=80), S("rpg80:wood_03", r=r, g=-2), S("swish:2", r=.7, g=-5, at=.01), whoosh(.42, 3000, 600, q=1.6, g=-9, at=.02, peak=.12), S("bang:bang_10", r=.8, lp=1500, g=-12, at=.01), lvl="cannon", cut=.6)
    for i, (b, r) in enumerate([("cannon_02", .95), ("bang_07", .9), ("bang_09", 1.0)]):
        clip(f"cannon{i + 1}", S("bang:" + b, r=r, d=.6, lp=3400), tone(190, 62, .26, -7, sat=2.2), S(f"combat:impact_punch_heavy_00{i + 2}", r=.9, g=-5), lvl="cannon", cut=.62, fo=.25, lp=5000)
    for i, r in enumerate([.7, .78]):
        clip(f"mortar{i + 1}", tone(250, 78, .34, -4, sat=2.4), S("combat:impact_punch_heavy_000", r=r, g=-2), S("bang:cannon_02", r=r, d=.5, lp=1800, g=0), S("sfx1:plop_01", r=.45 * r, g=-9), lvl="cannon", cut=.75, fo=.3, lp=4000)
    clip("fire1", S("combat:Fire_Spell_Impact_1", t=.38, d=.8, lp=4200, fi=.01), S("rpg80:spell_fire_04", d=.7, lp=5000, g=-8), lvl="spell", cut=.85, fo=.35)
    clip("fire2", S("flare:powers/fireball", r=1.05, hp=90), S("combat:Fire_Spell_Impact_5", t=.22, d=.6, lp=4200, g=-3, fi=.02), lvl="spell", cut=.75, fo=.3)
    clip("fire3", S("flare:powers/burn", t=.06, r=1.15, hp=110), S("rpg80:spell_fire_05", t=.1, d=.75, r=1.15, lp=4500, g=-6), lvl="spell", cut=.75, fo=.3)
    clip("ice1", S("combat:Ice_Spell_Impact_5", t=.1, d=.5, hp=250, lp=5000, g=-4), S("sfx2:glass_01", r=.8, g=-4), S("sfx2:glass_01", r=1.0, g=-7, at=.07), bells(N("E6 A6 C7"), .04, .35, -7, .01), dec=4, lvl="spell", cut=.6, fo=.25, lp=6000)
    clip("ice2", S("combat:Ice_Spell_Impact_4", t=.3, d=.45, hp=250, lp=5000, g=-4, fi=.01), S("sfx2:glass_05", r=.65, g=-5), bells(N("C7 G6 A6"), .045, .35, -7, .01), dec=4, lvl="spell", cut=.6, fo=.25, lp=6000)
    clip("ice3", S("combat:Ice_Spell_Impact_5", t=.16, d=.5, r=1.2, hp=250, lp=5000, g=-5), S("sfx1:glass_04", r=.7, g=-6), bells(N("A6 E6 G6"), .04, .35, -7, .01), dec=4, lvl="spell", cut=.6, fo=.25, lp=6000)
    clip("blizzard1", S("combat:Wind_Spell_Impact_2", t=.05, d=1.6, hp=180, lp=3500, fi=.12, fo=.5), S("combat:Ice_Spell_Impact_1", t=.3, d=1.2, hp=300, lp=4500, g=-5, fi=.1, fo=.5), S("aval:gust", r=.9, g=-2), bells(N("D6 A6 E6 C7"), .13, .7, -9, .15), lvl="spell", cut=1.6, fo=.6)
    clip("blizzard2", S("combat:Wind_Spell_Impact_1", t=.1, d=1.5, hp=180, lp=3500, fi=.12, fo=.5), S("combat:Ice_Spell_Impact_2", t=.15, d=1.2, hp=300, lp=4500, g=-5, fi=.1, fo=.5), S("aval:gust", r=1.05, g=-2), bells(N("A6 E6 D6 G6"), .13, .7, -9, .15), lvl="spell", cut=1.6, fo=.6)
    for i, (z, r, g) in enumerate([("ZapLauncher_01", 1.1, 0), ("HeavyZap", 1.15, 0), ("ZapLauncher_02", 1.3, 0), ("ElectroZap", .8, 0)]):
        clip(f"zap{i + 1}", S("combat:" + z, r=r, d=.4, hp=160, lp=3000, g=g, fo=.2), S("combat:EnergyZap", r=.9 + .1 * i, lp=3500, g=-5), dec=5, lvl="shot", cut=.34, fo=.16, lp=5000)
    clip("thunder1", S("combat:Lightning_Spell_Impact_1", t=.43, d=1.1, hp=90, lp=3600, fi=.004, fo=.6), S("combat:HeavyZap", lp=2500, g=-5), tone(130, 52, .6, -10, sat=2), lvl="cannon", cut=1.1, fo=.6)
    clip("thunder2", S("combat:Lightning_Spell_Impact_4", t=.86, d=1.1, hp=90, lp=3600, fi=.004, fo=.6), S("combat:ZapLauncher_01", lp=2500, g=-4), tone(140, 56, .6, -10, sat=2), lvl="cannon", cut=1.1, fo=.6)
    clip("magic1", S("flare:powers/teleport", t=.1, d=.5, r=1.2, g=0, fi=.02, fo=.12), S("cure:3", r=.75, g=-6), dec=4, lvl="shot", cut=.6, fo=.2)
    clip("magic2", S("magical:1", t=.12, d=.62, r=1.6, g=0, fi=.01, fo=.1), S("flare:powers/teleport", t=.2, d=.4, r=1.45, g=-4, fi=.02), bells(N("E6"), .1, .4, -12, .2), dec=4, lvl="shot", cut=.6, fo=.25)
    clip("magic3", S("cure:2", r=.8, d=.6, g=-3), S("flare:powers/teleport", t=.12, d=.5, r=1.32, g=0, fi=.02, fo=.12), dec=4, lvl="shot", cut=.6, fo=.2)
    clip("arcane1", S("flare:powers/shield", r=.8, g=-3, fi=.02), S("magical:2", t=.02, d=.75, r=1.05, g=0, fi=.02, fo=.4), S("flare:powers/teleport", r=.85, g=-5, fi=.03), dec=2, lvl="spell", cut=.9, fo=.35, echo=.15)
    clip("arcane2", S("magical:3", t=.1, d=.9, r=.8, g=-1, fi=.02, fo=.4), S("flare:powers/teleport", r=.75, g=-2, fi=.03), tone(196, 294, .6, -8, att=.08), dec=2.5, lvl="spell", cut=.9, fo=.35, echo=.15)
    clip("seeker1", S("cure:2", r=.62, g=0), whoosh(.4, 700, 2600, g=-10), tone(440, 1250, .35, -13, att=.05), dec=2, lvl="spell", cut=.9, fo=.3)
    clip("seeker2", S("cure:7", t=.05, d=.7, r=.72, g=0, fo=.3), whoosh(.45, 600, 2400, g=-10), tone(392, 1175, .4, -13, att=.05), dec=2, lvl="spell", cut=.9, fo=.3)
    clip("drum1", wd(0), wd(.2, -1, .8), lvl="step", cut=.6, fo=.2, lp=3000)
    clip("drum2", wd(0, -1, 1.1), wd(.1, -4, 1.1), wd(.2, 0, .8), lvl="step", cut=.6, fo=.2, lp=3000)
    # ---- Hits
    for i in range(4):
        clip(f"thunk{i + 1}", S(f"combat:impact_punch_medium_00{i + 1}", r=1.15, d=.16), S(f"wood:{['wood_hit_08', 'wood_hit_07', 'wood_hammer_02', 'wood_hit_05'][i]}", r=.9, lp=2200, g=-6), lvl="step", cut=.18, fo=.1, lp=3500)
    for i, (m, r) in enumerate([("clink1_0", .85), ("thud3", 1.1), ("clink3", .62), ("thud2", .9)]):
        clip(f"clank{i + 1}", S("metal:" + m, r=r, lp=4000), S(f"combat:impact_punch_medium_00{i}", r=1.1, g=-9), lvl="hit", cut=.28, fo=.12, lp=5000)
    clip("spook1", S("adude:shade11", t=.04, d=.5, r=1.1, lp=2800, hp=250, fi=.04, fo=.25), lvl="step", cut=.45, fo=.2)
    clip("spook2", S("adude:shade10", t=.04, d=.5, r=1.0, lp=2800, hp=250, fi=.04, fo=.25), lvl="step", cut=.45, fo=.2)
    for i, (b, r, b2) in enumerate([("bang_03", .95, "bang_06"), ("cannon_04", .9, "bang_09"), ("bang_01", .85, "bang_07")]):
        clip(f"boom{i + 1}", S("bang:" + b, r=r, d=.8, lp=3200), S("bang:" + b2, r=.75, d=.6, lp=2200, g=-4), tone(165, 48, .45, -7, sat=2.5), S("combat:low_frequency_explosion_001", r=1.6, g=-4), lvl="boom", cut=.95, fo=.45, lp=4500)
    clip("shatter1", S("sfx2:glass_03", r=.85, hp=200, lp=5000), bells(N("C7 G6 E6 A6"), .035, .3, -9, .02), S("combat:impact_punch_medium_002", g=-7), lvl="spell", cut=.55, fo=.2, lp=5500)
    clip("shatter2", S("sfx2:glass_02", r=.9, hp=200, lp=5000), bells(N("A6 E6 C7 G6"), .035, .3, -9, .02), S("combat:impact_punch_medium_003", g=-7), lvl="spell", cut=.55, fo=.2, lp=5500)
    # ---- Monsters: little cartoon yelps and soft poofs, never a scream
    poof = lambda at=.05, g=-9: mix(whoosh(.22, 1200, 400), tone(170, 80, .12, -7, sat=2))[1] * db(g)
    P = lambda at=.05, g=-9: (at, poof(at, g))
    for i, (v, r, d) in enumerate([("1", 1.22, None), ("11", 1.3, None), ("5", 1.2, None), ("9", 1.4, .42), ("6", 1.32, None)]):
        clip(f"goblin{i + 1}", S("gobs:" + v, r=r, d=d, lp=3600), P(.06), lvl="die", cut=.36, fo=.12, lp=5000)
    clip("slime1", S("rpg80:creature_slime_02", lp=4000, hp=100), S("adude:slime8", r=.9, lp=4000, g=-3), S("wet:bubble_02", r=1.1, g=-6, at=.1), lvl="die", cut=.5, fo=.15, lp=5000)
    clip("slime2", S("flare:enemies/antlion_die", d=.5, r=1.1, lp=2800, hp=120, fo=.3), S("adude:slime6", r=.85, lp=4000, g=-2, at=.02), S("wet:bubble_01", r=1.3, d=.4, g=-7, at=.08), lvl="die", cut=.5, fo=.18, lp=5000)
    clip("slime3", S("crea2:slime_02", r=1.1, lp=4000), S("rpg80:creature_slime_02", r=1.2, lp=3000, g=-3), S("sfx1:plop_02", r=.8, g=-5, at=.2), lvl="die", cut=.5, fo=.15, lp=5000)
    clip("mini1", S("adude:slime5", r=1.15, lp=4500), S("sfx1:plop_01", r=1.1, g=-3, at=.06), lvl="die", cut=.28, fo=.08, lp=5000)
    clip("mini2", S("adude:slime4", r=1.2, lp=4500), S("sfx1:plop_02", r=1.2, g=-3, at=.02), lvl="die", cut=.28, fo=.08, lp=5000)
    clip("mini3", S("adude:slime2", r=1.2, lp=4500), S("sfx1:plop_01", r=1.4, g=-3, at=.05), lvl="die", cut=.28, fo=.08, lp=5000)
    for i, (v, r) in enumerate([("2", 1.5), ("8", 1.55), ("7", 1.35)]):
        clip(f"wolf{i + 1}", S("gobs:" + v, r=r, lp=3600), whoosh(.22, 700, 2200, g=-10, at=.03), P(.05, -10), lvl="die", cut=.34, fo=.12, lp=5000)
    for i, (v, r, d) in enumerate([("ogre1", .95, None), ("ogre5", .85, None), ("giant2", 1.0, .5), ("ogre4", .95, .45)]):
        clip(f"orc{i + 1}", S("adude:" + v, r=r, d=d, lp=2600, fo=.15), S("combat:impact_punch_heavy_003", r=.85, g=-4, at=.2), P(.2, -10), lvl="die", cut=.62, fo=.2, lp=4500)
    clip("knight1", S("kenney:metalPot1", d=.45, r=.95, lp=4200), S("adude:chainmail2", lp=4000, g=-5, at=.05), S("combat:impact_punch_heavy_001", g=-5, at=.06), lvl="die", cut=.6, fo=.2, lp=5000)
    clip("knight2", S("kenney:metalPot3", r=.8, d=.5, lp=4000), S("adude:chainmail1", lp=4000, g=-6, at=.08), S("combat:impact_punch_heavy_002", g=-5, at=.04), lvl="die", cut=.62, fo=.2, lp=5000)
    clip("knight3", S("wood:metal_sheet_06", r=.85, lp=4000), S("kenney:metalPot1", d=.3, r=1.2, lp=4200, g=-4, at=.12), S("adude:armor-light", lp=3500, g=-6), lvl="die", cut=.6, fo=.2, lp=5000)
    ooo = lambda f, d=.8, g=0.: mix(tone(f, f * .42, d, 0, att=.06, curve=2, vib=.02), tone(f * 1.012, f * .43, d, -3, att=.08, curve=2, vib=.015), tone(f * 2, f * .85, d * .8, -14, att=.06, curve=3))[1] * db(g)
    clip("ghost1", (0, ooo(700, .75)), S("adude:shade12", t=.05, d=.8, r=1.05, lp=3000, hp=200, g=-5, fi=.05, fo=.35), lvl="die", cut=.85, fo=.4, echo=.25)
    clip("ghost2", (0, ooo(800, .65)), S("adude:shade13", t=.05, d=.7, r=1.1, lp=3000, hp=200, g=-5, fi=.05, fo=.35), lvl="die", cut=.8, fo=.4, echo=.25)
    clip("shaman1", S("gobs:4", r=1.1, d=.45, lp=3200, fo=.2), S("cure:1", r=.6, g=-5, at=.12), P(.1, -6), lvl="die", cut=.8, fo=.3)
    clip("shaman2", S("gobs:14", r=1.05, lp=3200), S("cure:8", r=.65, g=-5, at=.1), P(.1, -6), lvl="die", cut=.8, fo=.3)
    flap = lambda at, g=-5: S("aval:woosh0", r=.8, g=g, at=at)
    clip("bat1", S("flare:enemies/wyvern_phys", r=1.5, d=.4, lp=3200, hp=250, fo=.15), tone(1150, 620, .18, -7, att=.01), flap(.06), flap(.16, -8), lvl="die", cut=.4, fo=.12, lp=5000)
    clip("bat2", S("flare:enemies/wyvern_hit", r=1.45, d=.36, lp=2600, fo=.2), tone(1300, 700, .16, -6, att=.01), flap(.05), flap(.15, -8), lvl="die", cut=.4, fo=.12, lp=5000)
    clip("bat3", S("flare:enemies/wyvern_phys", r=1.7, d=.4, lp=3200, hp=250, fo=.15), tone(980, 1400, .07, -7, att=.01), tone(1400, 650, .16, -7, at=.07, att=.01), flap(.08), lvl="die", cut=.4, fo=.12, lp=5000)
    # ---- Bosses falling: the creature, then a big soft crash and settling rubble
    crash = lambda at, g=0., r=.8: [S("bang:bang_03", r=r, lp=2800, g=g, at=at), tone(150, 42, .6, g - 7, at=at, sat=2.6), S("combat:low_frequency_explosion_000", r=1.5, g=g - 4, at=at), S("flarec:environment/falling_rocks", t=.9, d=1.1, lp=3000, hp=150, g=g - 8, at=at + .12, fi=.1, fo=.6)]
    clip("bossdie_troll", S("flare:enemies/minotaur_die", r=.72, lp=2600), *crash(.62), lvl="boss", cut=2.1, fo=.7, lp=5000, echo=.15)
    clip("bossdie_golem", S("wood:metal_falling_01", r=.6, d=.95, lp=3200), S("kenney:metalPot1", r=.55, d=.5, lp=3000, g=-2), S("sfx1:metal_12", r=.75, lp=3000, g=-2, at=.2), *crash(.5), S("sfx1:gong_02", r=.6, g=-6, at=.5), lvl="boss", cut=2.1, fo=.7, lp=5000, echo=.12)
    clip("bossdie_dragon", S("troll:troll-roars", t=3.02, d=.95, r=.85, lp=2800, fo=.4), S("flare:enemies/wyvern_ment", t=.2, d=.8, r=.8, lp=2200, g=-5, fi=.1, fo=.4), *crash(.85), lvl="boss", cut=2.3, fo=.7, lp=5000, echo=.15)
    clip("bossdie_lord", S("flare:enemies/skeleton_die", r=.85, lp=3800), S("flare:enemies/skeleton_hit", r=.8, lp=3500, g=-3, at=.3), (.05, ooo(440, 1.2, -4)), S("sfx1:gong_02", r=.7, g=-5, at=.5), *crash(.6, -2), lvl="boss", cut=2.1, fo=.7, lp=5000, echo=.2)
    clip("howl1", S("aval:howl", r=.82, lp=2500, fi=.04, fo=.3), S("aval:howl", r=.98, lp=2200, g=-9, at=.45, fi=.05, fo=.3), lvl="die", cut=1.7, fo=.4, echo=.35)
    clip("howl2", S("aval:howl", r=.74, lp=2500, fi=.04, fo=.3), S("aval:howl", r=.9, lp=2200, g=-9, at=.6, fi=.05, fo=.3), lvl="die", cut=1.8, fo=.4, echo=.35)
    # Boss voices (after the horn, and for roar())
    dragon = [S("deep:monster_roar", t=.05, d=2.3, r=1.6, lp=2600, hp=110, fi=.08, fo=.6), S("troll:troll-roars", t=1.78, d=1.0, r=.82, lp=2600, g=-1, at=.04, fi=.04, fo=.45), S("flare:enemies/wyvern_ment", t=.15, d=.9, r=.75, lp=2400, g=-7, at=.1, fi=.1, fo=.4)]
    clip("call_dragon", *dragon, lvl="call", cut=1.8, fo=.6, lp=4500, echo=.18)
    clip("call_troll", S("troll:troll-roars", t=0, d=1.05, r=.78, lp=2500, fi=.03, fo=.45), S("flare:enemies/minotaur_die", t=0, d=.5, r=.7, g=-3, at=.12, lp=2200), lvl="call", cut=1.6, fo=.5, lp=4500, echo=.18)
    clip("call_golem", *[q for k in range(3) for q in (S("sfx1:metal_08", r=.7 + .04 * k, lp=2200, at=k * .42), S("combat:impact_punch_heavy_000", r=.7, g=-1, at=k * .42), S("kenney:metalPot3", r=.5, d=.2, lp=2400, g=-9, at=k * .42 + .05))], S("flare:environment/stone_open", t=.6, d=1.4, lp=1800, hp=120, g=-7, fi=.2, fo=.5), lvl="call", cut=1.6, fo=.5, lp=4000, echo=.2)
    clip("call_lord", S("flare:enemies/skeleton_die", r=.95, lp=3500, g=0), (.0, ooo(330, 1.6, -1)), (.12, ooo(392, 1.5, -3)), S("flare:enemies/skeleton_phys", r=.8, lp=2200, g=-6, fi=.2, fo=.5), S("sfx1:gong_02", r=.55, g=-3, at=.1), lvl="call", cut=1.8, fo=.6, lp=4500, echo=.3)
    clip("roar1", S("troll:troll-roars", t=1.78, d=1.1, r=.9, lp=2700, fi=.02, fo=.45), S("deep:monster_roar", t=.1, d=1.6, r=1.7, lp=2400, hp=120, g=-3, fi=.05, fo=.5), lvl="call", cut=1.3, fo=.5, lp=4500, echo=.15)
    clip("roar2", S("crea2:monster_20", r=.85, lp=2800, fo=.4), S("troll:troll-roars", t=3.02, d=1.0, r=.8, lp=2600, g=-2, fi=.02, fo=.45), lvl="call", cut=1.3, fo=.5, lp=4500, echo=.15)
    clip("heal1", S("cure:4", r=.6, g=-2, fi=.02), S("combat:Healing_Spell_Impact_6", t=.15, d=1.0, lp=4200, g=-5, fi=.1, fo=.5), lvl="hit", cut=1.1, fo=.5)
    clip("heal2", S("cure:6", r=.62, d=.8, g=-2, fi=.02, fo=.3), S("combat:Healing_Spell_impact_8", r=.8, t=.1, lp=4200, g=-5, fi=.1, fo=.4), lvl="hit", cut=1.1, fo=.5)
    clip("flame1", S("combat:Fire_Spell_Impact_3", t=.05, d=1.3, lp=3800, hp=120, fi=.05, fo=.5), S("rpg80:spell_fire_03", d=1.2, lp=4500, g=-7), S("deep:monster_roar", t=.1, d=1.4, r=1.7, lp=1800, g=-10, fi=.1, fo=.4), lvl="cannon", cut=1.3, fo=.5)
    # ---- The battle
    clip("wave1", horn(196, .42, -2), horn(294, 1.15, 0, .4), horn(294 * 1.006, 1.1, -5, .41), horn(147, 1.1, -5, .41), wd(0, -3), wd(.2, -5), wd(.4, -1, .85), lvl="fan", cut=1.75, fo=.5, lp=5000, echo=.25)
    clip("wave2", horn(196, .24, -3), horn(196, .24, -3, .24), horn(294, 1.1, 0, .48), horn(392 * .997, 1.0, -7, .5), horn(147, 1.1, -5, .48), wd(0, -3), wd(.24, -4), wd(.48, -1, .85), lvl="fan", cut=1.75, fo=.5, lp=5000, echo=.25)
    clip("bosshorn", horn(110, .8, 0, 0, 2200, 185), horn(147, .8, -4, .02, 2200, 185), horn(104, 1.3, 0, .62, 2200, 185), horn(139, 1.3, -4, .62, 2200, 185), S("braam:theircoming3", d=1.9, r=1.35, lp=1500, hp=90, g=-9, fi=.05, fo=.6), wd(0, -1, .85), wd(.31, -4, .85), wd(.62, 0, .75), wd(.93, -4, .85), wd(1.08, -3, .85), lvl="horn", cut=1.9, fo=.6, lp=4000, echo=.25)
    clip("clear1", S("fanfare:fanfare_3", lp=3800), S("drums:cymbal0", r=.8, lp=5000, g=-15, at=1.03), wd(.49, -13), wd(1.03, -10, .85), bells(N("C6 E6 G6 C7"), .08, .9, -9, 1.1), lvl="fan", cut=2.6, fo=.7, lp=6000, echo=.22)
    for i, (a, b, r) in enumerate([("doorClose_4", "wood_slam_03", .85), ("doorOpen_1", "wood_slam_04", .8), ("doorClose_4", "wood_close_01", .75)]):
        clip(f"gate{i + 1}", S("kenney:" + a, t=.0 if i == 1 else .05, d=.4, r=r, lp=2800, fo=.15), S("wood:" + b, r=.75, lp=2600, g=-2), tone(180, 65, .3, -8, sat=2.4), S("wood:metal_slam_01", r=.9, lp=2800, g=-8, at=.01), lvl="cannon", cut=.6, fo=.25, lp=4000)
    clip("fall", *crash(0, 0, .75), S("flarec:environment/falling_rocks", t=.3, d=2.0, lp=2800, hp=140, g=-3, at=.15, fi=.1, fo=1.0), *crash(.5, -5, .7), horn(392, .55, -6, .75), horn(330, .55, -6, 1.2), horn(262, 1.1, -5, 1.65), lvl="boss", cut=3.0, fo=.9, lp=4500, echo=.25)
    for i, (r, w) in enumerate([(1.0, "wood_hammer_01"), (1.1, "wood_hammer_01"), (.92, "wood_hit_07")]):
        clip(f"build{i + 1}", S("wood:" + w, r=r, lp=3800, g=-2), S("wood:" + w, r=r * 1.08, lp=3800, g=-3, at=.11), S("wood:wood_close_01", r=.8, lp=3000, at=.23), tone(170, 70, .18, -10, at=.23, sat=2), S("anvil:forger", t=.58, d=.3, r=.8, lp=4000, g=-14, at=.11), lvl="cannon", cut=.48, fo=.15, lp=5000)
    clip("upgrade1", S("anvil:forger", t=.56, d=.7, r=.7, lp=3800, g=-6, fo=.4), S("wood:wood_hammer_01", g=-9), bells(N("G4 C5 E5 G5 C6"), .065, .8, -1, .06), whoosh(.5, 500, 3000, g=-13), lvl="ui", cut=1.2, fo=.4, echo=.15)
    clip("special1", S("combat:Healing_Spell_Impact_5", t=.1, d=1.2, lp=4500, g=-5, fi=.1, fo=.5), horn(262, 1.1, -3, .25), horn(392, 1.1, -4, .25), horn(523, 1.0, -6, .25), tone(150, 50, .5, -9, at=.25, sat=2.2), S("drums:cymbal0", r=.7, lp=4500, g=-12, at=.25), bells(N("C6 E6 G6 C7"), .07, .9, -8, .35), lvl="fan", cut=1.8, fo=.6, lp=6000, echo=.2)
    clip("sell1", S("rpg80:item_coins_04", d=.75, r=.95, lp=5000), S("rpg80:item_coins_01", g=-3, at=.12, lp=5000), lvl="coin", cut=.8, fo=.35, lp=6000)
    clip("sell2", S("rpg80:item_coins_02", lp=5000), S("rpg80:item_coins_03", r=.92, g=-2, at=.14, lp=5000), lvl="coin", cut=.8, fo=.3, lp=6000)
    for i, (c, r) in enumerate([("item_coins_01", 1.0), ("item_coins_03", 1.05), ("item_coins_01", 1.12)]):
        clip(f"coin{i + 1}", S("rpg80:" + c, d=.36, r=r, lp=5000), bells(N("E6 A6" if i < 2 else "G6 C7"), .07, .35, -5), lvl="coin", cut=.48, fo=.2, lp=6000)
    clip("meteor1", whoosh(.85, 2400, 420, q=.9, g=0, peak=.8), tone(1050, 190, .85, -9, att=.25, curve=.6), S("combat:Fire_Spell_Impact_2", t=0, d=.72, lp=2600, g=-4, fi=.15, fo=.1), lvl="spell", cut=.85, fo=.12, lp=5000)
    clip("impact1", S("combat:Fire_Spell_Impact_1", t=.39, d=1.2, lp=3600, fi=.003, fo=.6), S("combat:Earth_Spell_Impact_3", t=.48, d=1.1, lp=3200, hp=100, g=-3, fi=.003, fo=.5), S("bang:bang_03", r=.7, lp=2500, g=-1), tone(160, 38, .9, -6, sat=2.8), S("flarec:environment/falling_rocks", t=1.0, d=1.2, lp=2800, hp=150, g=-9, at=.35, fi=.15, fo=.7), lvl="boss", cut=1.8, fo=.8, lp=4500, echo=.12)
    clip("beat1", tone(120, 70, .16, 0, sat=2.2), tone(105, 62, .18, -2, at=.17, sat=2.2), S("flare:heartbeat", d=.4, r=1.7, g=-6), lvl="step", cut=.42, fo=.12, lp=900)
    # ---- Heroes
    for i in range(3):
        m = ["melee_attack", "melee_attack_2", "melee_attack_3"][i]
        clip(f"swing_knight{i + 1}", S("flare:" + m, r=.95, hp=120), whoosh(.22, 1800, 700, g=-6), S("kenney:knifeSlice", t=.1, r=.8, lp=4200, g=-12, at=.03), lvl="shot", cut=.3, fo=.12, lp=5500)
        clip(f"swing_ninja{i + 1}", S(f"swish:{11 + i}", r=1.2), S(f"swish:{10 + i}", r=1.4, g=-3, at=.07), whoosh(.14, 2600, 1300, g=-7, at=.01), lvl="shot", cut=.24, fo=.1, lp=5500)
        clip(f"swing_viking{i + 1}", S(f"adude:swing{['2', '', '3'][i]}", r=.55), S(f"swish:{[2, 5, 8][i]}", r=.65, g=-1), whoosh(.3, 1100, 380, g=-4), S("combat:impact_punch_heavy_004", r=.9, g=-8, at=.12), lvl="shot", cut=.38, fo=.14, lp=4500)
        clip(f"swing_wizard{i + 1}", S("combat:EnergyZap", r=.8 + .08 * i, lp=3500, g=-4), S(f"cure:{[3, 1, 8][i]}", r=.85, d=.4, g=-4, fo=.2), S("flare:powers/teleport", t=.25, d=.35, r=1.5, g=-3, fi=.02), dec=5, lvl="shot", cut=.45, fo=.2, lp=5500)
    clip("power_knight", S("flare:powers/warcry", t=0, d=1.3, r=1.05, lp=3200, fo=.5), S("anvil:forger", t=.56, d=.8, r=.75, lp=4000, g=-6, at=.1, fo=.5), horn(392, .8, -6, .1), horn(294, .8, -6, .1), whoosh(.4, 700, 2600, g=-9), lvl="call", cut=1.5, fo=.5, lp=5500, echo=.15)
    clip("power_ninja", *[S(f"swish:{10 + k % 4}", r=1.0 + .08 * k, g=-1 - k * .4, at=k * .085) for k in range(6)], *[whoosh(.16, 2600 - 200 * k, 1200, g=-6, at=k * .17) for k in range(3)], S("kenney:knifeSlice", r=.85, t=.08, lp=4200, g=-9, at=.42), S("combat:impact_punch_heavy_002", g=-2, at=.56), bells(N("A5 E6 A6"), .05, .5, -10, .56), lvl="call", cut=1.1, fo=.3, lp=5500, echo=.15)
    clip("power_viking", S("adude:giant5", r=.95, lp=2600, g=-2), S("tiny:metal-hammer-hit-02", r=.75, lp=3000, g=-2, at=.42), S("flare:powers/quake", r=1.35, g=-1, at=.42), S("combat:Earth_Spell_Impact_2", t=.32, d=.5, lp=3000, hp=110, g=-2, at=.42, fo=.3), tone(170, 48, .5, -7, at=.42, sat=2.5), lvl="call", cut=1.5, fo=.5, lp=5000, echo=.12)
    clip("power_wizard", S("combat:Retro_Charge_Magic_11", d=.9, r=1.1, lp=3200, g=-5, fi=.05, fo=.3), S("magical:3", d=1.4, r=1.0, g=-2, fi=.02, fo=.6), S("combat:Healing_Spell_Impact_5", t=.1, d=1.1, lp=4500, g=-7, fi=.1, fo=.5), bells(N("D5 A5 D6 E6 A6"), .08, .9, -6, .35), tone(150, 60, .4, -11, at=.35, sat=2), lvl="call", cut=1.7, fo=.6, lp=6000, echo=.2)
    clip("levelup1", S("flare:level_up", d=1.6, r=1.06, g=-3, fo=.5), bells(N("C5 E5 G5 C6 E6 G6"), .075, 1.0, -1, .05), S("drums:cymbal0", r=.8, lp=5000, g=-15, at=.42), lvl="ui", cut=1.8, fo=.6, lp=6500, echo=.18)


def credits():
    lines = ["# Sound credits", "",
             "`td.mp3` holds every recorded sound in the tower defense game. It mixes recordings by the people below.",
             "Because some of them are CC BY-SA 3.0 (from the open-source game Flare), **the whole sprite `td.mp3` is shared under",
             "[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)**: you may reuse it, even commercially, if you credit these",
             "artists and share your version under the same license.", "",
             "**Changes made here:** every sound was cut, converted to 24 kHz mono, pitched, filtered, faded and evened out in loudness,",
             "and most clips layer several recordings together with soft bells, whooshes and thumps generated by `tools/pack_sounds.py`.", "",
             "Licenses: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (public domain), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/),",
             "[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).", ""]
    groups = {}
    for ref, u in used.items(): groups.setdefault((u[0], u[3]), {}).setdefault((u[1], u[2]), []).append(u[4])
    for (title, page), by in sorted(groups.items(), key=lambda k: (not k[0][0].startswith("Flare"), k[0][0].lower())):
        lines += [f"## {title}", "", page, ""]
        if title.startswith("Flare"):
            lines += ["Flare is Copyright 2010-2013 Clint Bellanger and contributors; its art and data files are released under CC BY-SA 3.0. The artists below are from",
                      "[Flare's per-file credits](https://github.com/flareteam/flare-game/wiki/Credits) and commit notes, with the license each artist gave. Files are in `mods/fantasycore/soundfx/`",
                      "(falling_rocks is in `mods/empyrean_campaign/soundfx/`). Bart K's sounds come by way of [OpenGameArt.org](https://opengameart.org).", ""]
        if title.startswith("150"): lines += ["Put together by Untamed Pixels. Its LICENSES.txt names these CC0 sources:", ""]
        for (author, lic), files in sorted(by.items()): lines.append(f"- **{author}** ({lic}): " + ", ".join(f"`{f.rsplit('/', 1)[-1]}`" for f in sorted(set(files))))
        lines.append("")
    (out_dir / "CREDITS.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def check():
    """Decodes the finished mp3 and tests every clip: not silent, no clipping, starts right away, matches the index."""
    idx = json.loads((out_dir / "index.json").read_text(encoding="utf-8"))
    a, sr = sf.read(out_dir / idx["file"], dtype="float32", always_2d=True); a = a[:, 0]
    shift = np.argmax(np.abs(a[: sr * 2]) > .25) / sr - idx["marker"]  # found the same way the game does
    bad, ends = [], LEAD - GAP
    print(f"decoder shift {shift * 1000:.1f} ms, whole file peak {np.abs(a).max():.3f}\n{'clip':16}{'start':>8}{'dur':>7}{'peak':>7}{'rms dB':>8}{'onset ms':>9}{'gain':>7}{'heard dB':>9}")
    for n, (st, du, g) in idx["clips"].items():
        s = int((st + shift) * sr); x = a[s: s + int(du * sr)]; gap = a[s - int(.1 * sr): s - int(.03 * sr)]
        pk, rms = np.abs(x).max(), np.sqrt((x ** 2).mean())
        e = np.sqrt(np.convolve(x ** 2, np.ones(120) / 120, "same")); on = np.argmax(e > e.max() * .03) / sr * 1000
        why = [w for w, t in (("silent", rms < .01), ("clips", pk >= .99), ("late", on > 15), ("overlap", st < ends + GAP - .002), ("noisy gap", np.abs(gap).max() > .02), ("cut short", len(x) < int(du * sr))) if t]
        ends = st + du
        if why: bad.append((n, why))
        print(f"{n:16}{st:8.3f}{du:7.2f}{pk:7.2f}{20 * np.log10(rms):8.1f}{on:9.1f}{g:7.2f}{loud(x * g):9.1f}{'  <-- ' + ', '.join(why) if why else ''}")
    print("problems:", bad or "none"); return not bad


def main():
    out_dir.mkdir(exist_ok=True)
    build_clips()
    t = np.arange(int(SR * .012)) / SR
    parts = [np.zeros(int(SR * MARKER_AT)), .7 * np.sin(2 * np.pi * 1500 * t)]
    parts.append(np.zeros(int(SR * LEAD) - sum(map(len, parts))))
    pos, index = int(SR * LEAD), {"file": "td.mp3", "marker": MARKER_AT, "clips": {}}
    for name, (a, lvl) in CLIPS.items():
        gain = min(db(LEVEL[lvl] - loud(a)), db(LEVEL[lvl] + 12 - loud(a, ear=False)))  # the second part keeps deep booms gentle in headphones
        index["clips"][name] = [round(pos / SR, 4), round(len(a) / SR, 4), round(float(gain), 3)]
        parts += [a, np.zeros(int(SR * GAP))]; pos += len(a) + int(SR * GAP)
    audio = np.concatenate(parts).astype(np.float32)
    sf.write(out_dir / "td.mp3", audio, SR, format="MP3", bitrate_mode="VARIABLE", compression_level=.15)
    (out_dir / "index.json").write_text(json.dumps(index, separators=(",", ":")), encoding="utf-8")
    credits()
    if "--check" in sys.argv and not check(): sys.exit(1)
    print(f"{len(CLIPS)} clips from {len(used)} source files, {len(audio) / SR:.0f} s, {(out_dir / 'td.mp3').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
