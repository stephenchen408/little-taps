"""Cuts the free songs we use in Punch into loops, and writes music/index.json and music/CREDITS.md for all songs.

  tools/.venv/Scripts/python tools/pack_music.py <folder with the downloads>

Tempo and loop points were measured (every song holds one steady tempo). Loops are matched in loudness to our own songs (make_music.py).
"""
import sys, json, pathlib
import numpy as np, soundfile as sf
from make_music import SR, MARK, BEAT0, ROOT, SONGS, write

CC0, BY = "CC0 1.0", "CC BY 4.0"
INC = "https://incompetech.com/music/royalty-free/index.html?isrc="
# id, name, sticker, file, title, author, license, page, bpm, loop start (s), bars
FOUND = [
    ("groove", "The Groove", "🕺", "umplix-dance-pack/_cant_resist_the_groove.wav", "Can't Resist the Groove (Dance Music Pack)", "Umplix", CC0, "https://opengameart.org/content/dance-music-pack", 110, 8.750, 32),
    ("party", "Party Time", "🎉", "inc-who-likes-to-party/Who_Likes_to_Party.mp3", "Who Likes to Party", "Kevin MacLeod", BY, INC + "USUAN1200075", 117, 16.436, 28),
    ("carnival", "Carnival", "🥁", "inc-lagoa-v2/Lagoa_v2.mp3", "Lagoa v2", "Kevin MacLeod", BY, INC + "USUAN1100865", 130, 53.569, 40),
    ("destiny", "Rock Hero", "🎸", "nene-unchained-destiny/unchained_destiny_loop.wav", "Unchained Destiny [Rock]", "nene", CC0, "https://opengameart.org/content/unchained-destiny-rock", 127, .003, 32),
    ("utopia", "Laser Lights", "✨", "tnt-rhythm-pack-1/7_lost_utopia.wav", "Lost Utopia (Free Rhythm Game Music Pack 1)", "Tricks & Traps", CC0, "https://opengameart.org/content/free-rhythm-game-music-pack-1", 127, 75.593, 32),
]
class At: pass

def load(path, start, length):
    """The loop as mono at SR, plus a moment from just before it (to hide the seam)."""
    with sf.SoundFile(path) as f: r = f.samplerate; x = f.read(dtype="float32", always_2d=True).mean(1)
    n = len(x); m = round(n * SR / r); F = np.fft.rfft(x); y = np.fft.irfft(F[:m // 2 + 1] if m < n else F, m) * m / n
    i, k = round(start * SR), round(length * SR); y = np.concatenate([y, np.zeros(max(0, i + k - len(y)))]); out = y[i:i + k].copy(); f = min(i, round(.03 * SR))
    if f > 100: e = np.linspace(0, 1, f); out[-f:] = out[-f:] * (1 - e) + y[i - f:i] * e
    return out

if __name__ == "__main__":
    base = pathlib.Path(sys.argv[1]); songs = [dict(id=i, name=n, em=e, file=f"{i}.mp3", bpm=dict(zip(SONGS, (124, 100, 96, 112, 104)))[i], beat0=BEAT0, bars=32) for i, (n, e, _) in SONGS.items()]
    credits = ["# Music credits", "", "## Our own songs", "", *[f"- **{n}** (`{i}.mp3`): written and made for Little Taps with `tools/make_music.py`, no samples." for i, (n, e, _) in SONGS.items()], "", "## Free songs", "", "Trimmed to a loop, mixed to mono and matched in loudness with `tools/pack_music.py`. Checked and downloaded on 2026-12-22.", ""]
    for id, name, em, file, title, who, lic, page, bpm, start, bars in FOUND:
        y = load(base / file, start, bars * 4 * 60 / bpm); y /= np.percentile(np.abs(y), 99.6); g = 1.0
        for _ in range(14): o = np.tanh(y * g) * .85; g *= .2 / np.sqrt((o ** 2).mean())
        s = At(); s.bpm, s.bars = bpm, bars; write(id, s, o); songs.append(dict(id=id, name=name, em=em, file=f"{id}.mp3", bpm=bpm, beat0=BEAT0, bars=bars, credit=f"“{title.split(' (')[0].split(' [')[0]}” by {who}{' (incompetech.com)' if lic == BY else ''}, {lic}"))
        credits.append(f"- **{name}** (`{id}.mp3`): \"{title}\" by {who}, {lic}. {page}" + (f"\n  \"{title}\" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/" if lic == BY else ""))
    (ROOT / "index.json").write_text(json.dumps(dict(marker=MARK, songs=songs), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); (ROOT / "CREDITS.md").write_text("\n".join(credits) + "\n", encoding="utf-8", newline="\n")
