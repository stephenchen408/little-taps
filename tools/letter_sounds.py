"""The sound each letter makes ("b", not "bee"), cut out of syllables said by the same voice as the rest of the app.

    tools/.venv/Scripts/python tools/letter_sounds.py            makes all 26 and says how clean they are
    tools/.venv/Scripts/python tools/letter_sounds.py page.html  also writes a page to listen to them

Used by make_voice.py for the keys "snd:a" ... "snd:z". Held sounds (m, s, f, vowels) last about 0.8 s. Short ones (b, t, k ...) are cut right
after the letter, so they don't turn into "buh" and "tuh".
"""
import base64
import io
import pathlib
import sys

import numpy as np

SR = 24000
# letter: (kind, syllable in the engine's phonemes). hold: long; stop: short, voiced or not; vowel: long
SOUNDS = {
    "a": ("vowel", "ˈæː"), "e": ("vowel", "ˈɛː"), "i": ("vowel", "ˈɪː"), "o": ("vowel", "ˈɑː"), "u": ("vowel", "ˈʌː"),
    "f": ("hold", "fˈʌ"), "s": ("hold", "sˈʌ"), "h": ("breath", "hˈʌ"),
    "m": ("first", "mˈimi"), "n": ("first", "nˈini"), "l": ("first", "lˈʌv"), "r": ("first", "ɹˈiɹi"), "v": ("first", "vˈivi"), "z": ("first", "zˈizi"),
    "b": ("voiced", "bˈʌ"), "d": ("voiced", "dˈʌ"), "g": ("voiced", "ɡˈʌ"), "j": ("voiced", "ʤˈʌ"), "w": ("glide", "wˈʌ"), "y": ("glide", "jˈʌ"),
    "p": ("stop", "pˈʌ"), "t": ("stop", "tˈʌ"), "k": ("stop", "kˈʌ"), "c": ("stop", "kˈʌ"), "q": ("glide", "kwˈʌ"), "x": ("end", "fˈɑks"),
}
_k = None


def engine():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        here = pathlib.Path(__file__).parent
        models = sorted((here / ".cache").rglob("kokoro*.onnx")); voices = sorted((here / ".cache").rglob("voices*.bin"))
        _k = Kokoro(str(models[0]), str(voices[0]))
    return _k


def say(ph, speed=.8, voice="af_heart"):
    """The syllable, said after a lead-in and cut out at the pause (short inputs alone come out garbled)."""
    a = np.asarray(engine().create(f"nˈaʊ... {ph}.", voice=voice, speed=speed, lang="en-us", is_phonemes=True)[0], dtype=np.float32)
    n = 240; e = np.array([np.sqrt(np.mean(a[i:i + n] ** 2)) for i in range(0, len(a) - n, n)]); on = np.where(e > .012)[0]
    best, run, end = 0, 0, None
    for i in range(on[0], on[-1]):
        run = run + 1 if e[i] <= .012 else 0
        if run > best: best, end = run, i
    if best < 12: return None
    cut = a[max(0, (end + 1) * n - int(SR * .03)):]
    last = np.where(np.abs(cut) > .01)[0]
    return cut[:last[-1] + 240] if len(last) else None


def frames(a, ms=10):
    """For every 10 ms: loudness, how voiced (0 to 1), and the middle of the spectrum in Hz."""
    n = int(SR * ms / 1000); w = int(SR * .03); out = []
    for i in range(0, max(1, len(a) - w), n):
        x = a[i:i + w] * np.hanning(w); r = float(np.sqrt(np.mean(x ** 2))); ac = np.correlate(x, x, "full")[w - 1:]
        lo, hi = int(SR / 320), int(SR / 110); v = float(ac[lo:hi].max() / (ac[0] + 1e-9)) if r > .002 else 0.
        sp = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(w, 1 / SR); out.append((r, v, float((sp * f).sum() / (sp.sum() + 1e-12))))
    return np.array(out), n


def spread(core, seconds, voiced):
    """The steady part made longer. Voiced: whole vocal beats are repeated (so the pitch stays); breathy: short overlapping bits in random order."""
    L = int(SR * seconds)
    if voiced:
        ac = np.correlate(core, core, "full")[len(core) - 1:]; lo, hi = int(SR / 320), int(SR / 110); p = lo + int(np.argmax(ac[lo:hi])); g = 2 * p
        starts = list(range(0, max(1, len(core) - g), p)); out = np.zeros(L + 2 * g, dtype=np.float32); win = np.hanning(g + 1)[:g]; rng = np.random.default_rng(5); at = 0; j = 0; d = 1
        while at < L:
            s = starts[j]; seg = core[s:s + g]
            if at:  # line the beats up exactly
                ref = out[at:at + p]; c = [float(np.dot(ref, core[max(0, s + o):max(0, s + o) + p])) if s + o + g <= len(core) and s + o >= 0 else -1e9 for o in range(-p // 2, p // 2)]; s = max(0, s + int(np.argmax(c)) - p // 2); seg = core[s:s + g]
            out[at:at + len(seg)] += seg * win[:len(seg)]; at += p; j += d
            if j >= len(starts) or j < 0: d = -d; j = max(0, min(len(starts) - 1, j + 2 * d))
        out = out[:L]
    else:
        g = min(len(core), int(SR * .05)); hop = g // 2; win = np.hanning(g + 1)[:g]; rng = np.random.default_rng(7); out = np.zeros(L + g, dtype=np.float32)
        for i in range(0, L, hop): o = rng.integers(0, max(1, len(core) - g)); out[i:i + g] += core[o:o + g] * win
        out = out[:L]
    return out


def even(a, ms=24):
    """The same loudness from start to end, so a held sound doesn't flutter."""
    k = int(SR * ms / 1000); env = np.sqrt(np.convolve(a ** 2, np.ones(k) / k, mode="same")); mid = float(np.median(env)); return (a * mid / np.maximum(env, mid * .3)).astype(np.float32)


def ends(a, up=.03, down=.12):
    a = a.copy(); u, d = int(SR * up), min(len(a) // 2, int(SR * down)); a[:u] *= np.linspace(0, 1, u); a[-d:] *= np.linspace(1, 0, d) ** 1.5
    return a * (.8 / (float(np.max(np.abs(a))) or 1))


def make(letter):
    kind, ph = SOUNDS[letter]
    for speed in (.8, .7, .9, .75, 1.):
        a = say(ph, speed)
        if a is None: continue
        F, n = frames(a); loud = F[:, 0] > F[:, 0].max() * .08; vowel = (F[:, 0] > F[:, 0].max() * .55) & (F[:, 1] > .6); v0 = int(np.argmax(vowel)) if vowel.any() else len(F); on = int(np.argmax(loud))
        if kind == "vowel":
            idx = np.where(vowel)[0]
            if len(idx) < 8: continue
            m0, m1 = idx[0] + len(idx) // 4, idx[0] + 3 * len(idx) // 4; core = a[m0 * n:m1 * n + n]
            return ends(even(spread(core, .75, True))), a
        if kind == "first":  # said twice ("mimi"), the first sound stays the same for about a tenth of a second
            o, w = {"r": (2, 6), "v": (7, 6), "z": (7, 6), "l": (3, 6)}.get(letter, (2, 9)); core = a[(on + o) * n:(on + o + w) * n]
            return ends(even(spread(core, .8, True)), .04), a
        if kind == "hold":
            if v0 - on < 4: continue
            voiced = letter in "mnlrvz"; m0, m1 = on + max(1, (v0 - on) // 5), v0 - max(1, (v0 - on) // 5); core = a[m0 * n:max(m1, m0 + 4) * n]
            return ends(spread(core, .8, voiced), .04), a
        if kind == "breath":
            if v0 - on < 3: continue
            return ends(spread(a[on * n:v0 * n], .32, False), .03, .14), a
        if kind == "stop":  # the burst and its breath, up to where the voice starts
            if v0 - on < 3: continue
            return ends(np.concatenate([a[max(0, on * n - 120):v0 * n - int(n * .3)], np.zeros(240, dtype=np.float32)]), .002, .03), a
        if kind == "voiced":  # b, d, g, j: a very short touch of voice after the burst
            return ends(a[max(0, on * n - 240):(v0 + 5) * n], .003, .05), a
        if kind == "glide":
            return ends(a[max(0, on * n - 240):(v0 + 7) * n], .01, .08), a
        if kind == "end":  # the "ks" at the end of "box"
            e = len(F) - 1
            while e > 0 and F[e, 2] > 1800: e -= 1
            hiss = a[(e + 1) * n:]
            if len(hiss) < SR * .12: continue
            k = make("k")[0][:int(SR * .07)]; return ends(np.concatenate([k * .7, np.zeros(int(SR * .015), dtype=np.float32), hiss * (.8 / float(np.abs(hiss).max()))]), .002, .06), a
    raise SystemExit(f"no clean take for {letter}")


if __name__ == "__main__":
    import soundfile as sf
    rows = []
    for L in SOUNDS:
        s, whole = make(L); F, _ = frames(s); mid = F[len(F) // 5: -len(F) // 5 or None]
        voiced = float(np.median(mid[:, 1])) if len(mid) else 0; hz = float(np.median(mid[:, 2])) if len(mid) else 0
        want = {"s": hz > 4500, "f": hz > 2500, "h": voiced < .75, "z": hz > 1500, "m": hz < 700 and voiced > .7, "n": hz < 900 and voiced > .7}.get(L, voiced > .7 if SOUNDS[L][0] in ("vowel", "hold", "first") else len(s) / SR < .4)
        print(f"{L}  {SOUNDS[L][0]:6} {len(s) / SR:.2f} s  voiced {voiced:.2f}  {hz:5.0f} Hz  {'ok' if want else 'CHECK'}")
        b = io.BytesIO(); sf.write(b, s, SR, format="WAV", subtype="PCM_16"); rows.append((L, base64.b64encode(b.getvalue()).decode()))
    if len(sys.argv) > 1:
        words = dict(zip("abcdefghijklmnopqrstuvwxyz", "apple banana cat dog elephant fish grapes horse insect juice key lion moon nose octopus pig queen rainbow sun tree umbrella violin whale fox yarn zebra".split()))
        rows.sort(); cards = "".join(f'<button onclick="p(this)" data-s="{d}"><b>{L.upper()}{L}</b><span>{words[L]}</span></button>' for L, d in rows)
        pathlib.Path(sys.argv[1]).write_text('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Letter sounds</title><style>body{font:16px system-ui;margin:16px;background:#eef6ff;color:#173a5e}div{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:10px}button{padding:14px 6px;border:3px solid #173a5e;border-radius:16px;background:#fff;color:inherit;font:inherit}b{display:block;font-size:30px}button.on{background:#ffe08a}</style><h2>How each letter sounds</h2><p>Tap a letter. You should hear only its sound, not its name.</p><div>' + cards + '</div><script>function p(b){document.querySelectorAll(".on").forEach(x=>x.classList.remove("on"));b.classList.add("on");new Audio("data:audio/wav;base64,"+b.dataset.s).play()}</script>', encoding="utf-8"); print("page written")
