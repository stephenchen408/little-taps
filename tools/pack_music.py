"""Cuts the free songs we use in the camera games into loops, and writes music/index.json and music/CREDITS.md for all songs.

  tools/.venv/Scripts/python tools/pack_music.py <folder(s) with the downloads>

Only makes songs that have no mp3 yet (delete one to make it again); new songs go to the end of index.json.

Tempo and loop points were measured (every song holds one steady tempo). Loops are matched in loudness to our own songs (make_music.py).
"""
import sys, json, pathlib
import numpy as np, soundfile as sf
from make_music import SR, MARK, BEAT0, ROOT, SONGS, write

CC0, BY, KM = "CC0 1.0", "CC BY 4.0", "Kevin MacLeod"
INC = "https://incompetech.com/music/royalty-free/index.html?isrc="
# id, name, sticker, file, title, author, license, page, bpm, loop start (s), bars
FOUND = [
    ("groove", "The Groove", "🕺", "umplix-dance-pack/_cant_resist_the_groove.wav", "Can't Resist the Groove (Dance Music Pack)", "Umplix", CC0, "https://opengameart.org/content/dance-music-pack", 110, 8.750, 32),
    ("party", "Party Time", "🎉", "inc-who-likes-to-party/Who_Likes_to_Party.mp3", "Who Likes to Party", "Kevin MacLeod", BY, INC + "USUAN1200075", 117, 16.436, 28),
    ("carnival", "Carnival", "🥁", "inc-lagoa-v2/Lagoa_v2.mp3", "Lagoa v2", "Kevin MacLeod", BY, INC + "USUAN1100865", 130, 53.569, 40),
    ("destiny", "Rock Hero", "🎸", "nene-unchained-destiny/unchained_destiny_loop.wav", "Unchained Destiny [Rock]", "nene", CC0, "https://opengameart.org/content/unchained-destiny-rock", 127, .003, 32),
    ("utopia", "Laser Lights", "✨", "tnt-rhythm-pack-1/7_lost_utopia.wav", "Lost Utopia (Free Rhythm Game Music Pack 1)", "Tricks & Traps", CC0, "https://opengameart.org/content/free-rhythm-game-music-pack-1", 127, 75.593, 32),
]
# Second set (2026-12-23). Loops start and end where 8-bar phrases do (found from the chords, bar by bar)
FOUND2 = [
    ("surf", "Surf's Up", "🏄", "happy-bee-surf/Happy_Bee_-_Surf.mp3", "Happy Bee - Surf", "Kevin MacLeod", BY, INC + "USUAN1300015", 122, 47.237, 32),
    ("horn-rock", "Fire Rock", "🔥", "inc-hotrock/Hotrock.mp3", "Hotrock", "Kevin MacLeod", BY, INC + "USUAN1100201", 128, 45.327, 32),
    ("milkshake", "Milkshake Bop", "🍦", "malt-shop-bop/Malt_Shop_Bop.mp3", "Malt Shop Bop", "Kevin MacLeod", BY, INC + "USUAN1100496", 146, 19.752, 32),
    ("silly-polka", "Silly Polka", "🤪", "pixel-peeker-faster/Pixel_Peeker_Polka_-_faster.mp3", "Pixel Peeker Polka - faster", "Kevin MacLeod", BY, INC + "USUAN1100833", 145, 119.195, 40),
    ("hoedown", "Hoedown", "🤠", "river-valley/River_Valley_Breakdown.mp3", "River Valley Breakdown", "Kevin MacLeod", BY, INC + "USUAN1300032", 130, 44.330, 48),
]
# Third set (2026-12-24). A list of (start, bars) = parts played one after the other: here the two full-energy sections, without the quiet break between them
FOUND3 = [
    ("born-again", "Born Again", "🌟", "born-again/Born_Again.mp3", "Born Again", "radionarcotix and Decktonic", BY, "https://montoya.itch.io/born-again", 126, [(61.284, 32), (152.713, 32)], 64),
]
OWN = dict(zip(SONGS, [(124, 32), (100, 32), (96, 32), (112, 32), (104, 32), (140, 32), (128, 32), (120, 32), (136, 32), (150, 40), (132, 32)]))  # tempo, bars
class At: pass

def load(path, start, length):
    """The loop as mono at SR, plus a moment from just before it (to hide the seam)."""
    with sf.SoundFile(path) as f: r = f.samplerate; x = f.read(dtype="float32", always_2d=True).mean(1)
    n = len(x); m = round(n * SR / r); F = np.fft.rfft(x); y = np.fft.irfft(F[:m // 2 + 1] if m < n else F, m) * m / n
    i, k = round(start * SR), round(length * SR); y = np.concatenate([y, np.zeros(max(0, i + k - len(y)))]); out = y[i:i + k].copy(); f = min(i, round(.03 * SR))
    if f > 100: e = np.linspace(0, 1, f); out[-f:] = out[-f:] * (1 - e) + y[i - f:i] * e
    return out

def parts(path, start, bars, bpm):
    """A loop of one part, or of several joined on the bar line."""
    return np.concatenate([load(path, s, n * 240 / bpm) for s, n in (start if isinstance(start, list) else [(start, bars)])])

if __name__ == "__main__":
    old = [s["id"] for s in json.loads((ROOT / "index.json").read_text(encoding="utf-8"))["songs"]]; songs = [dict(id=i, name=n, em=e, file=f"{i}.mp3", bpm=OWN[i][0], beat0=BEAT0, bars=OWN[i][1]) for i, (n, e, _) in SONGS.items()]
    credits = ["# Music credits", "", "## Our own songs", "", *[f"- **{n}** (`{i}.mp3`): written and made for Little Taps with `tools/make_music.py`, no samples." for i, (n, e, _) in SONGS.items()], "", "## Free songs", "", "Trimmed to a loop, mixed to mono and matched in loudness with `tools/pack_music.py`. Checked and downloaded on 2026-12-22.", ""]
    for id, name, em, file, title, who, lic, page, bpm, start, bars in FOUND + FOUND2 + FOUND3:
        if id == FOUND2[0][0]: credits += ["", "Second set, prepared the same way. Checked and downloaded on 2026-12-23 (Hotrock: downloaded on 2026-12-22).", ""]
        if id == FOUND3[0][0]: credits += ["", "Third set, prepared the same way. Checked and downloaded on 2026-12-24.", ""]
        if not (ROOT / f"{id}.mp3").exists():
            y = parts(next(p for d in sys.argv[1:] if (p := pathlib.Path(d) / file).exists()), start, bars, bpm); y /= np.percentile(np.abs(y), 99.6); g = 1.0
            for _ in range(14): o = np.tanh(y * g) * .85; g *= .2 / np.sqrt((o ** 2).mean())
            s = At(); s.bpm, s.bars = bpm, bars; write(id, s, o)
        songs.append(dict(id=id, name=name, em=em, file=f"{id}.mp3", bpm=bpm, beat0=BEAT0, bars=bars, credit=f"“{title.split(' (')[0].split(' [')[0]}” by {who}{' (incompetech.com)' if who == KM else ''}, {lic}"))
        credits.append(f"- **{name}** (`{id}.mp3`): \"{title}\" by {who}, {lic}. {page}" + (f"\n  \"{title}\" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/" if who == KM else "\n  License: http://creativecommons.org/licenses/by/4.0/" if lic == BY else ""))
    songs.sort(key=lambda s: old.index(s["id"]) if s["id"] in old else len(old))
    (ROOT / "index.json").write_text(json.dumps(dict(marker=MARK, songs=songs), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); (ROOT / "CREDITS.md").write_text("\n".join(credits) + "\n", encoding="utf-8", newline="\n")
