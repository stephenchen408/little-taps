"""Makes a boss entrance ready for the app: python tools/clip.py troll [start] [end]
Black bars (Flow sometimes adds them) are found by themselves and cut off, keeping 16:9.
Reads art/inbox/clip-<name>.mp4 (as downloaded from Flow, not in git) and writes clips/<name>.mp4 (H.264, no sound track,
starts playing at once on iPhone) and clips/<name>.mp3 (the sound on its own, soft, fading out; the app plays it like its other sounds)."""
import sys, os, av, numpy as np
from fractions import Fraction
name = sys.argv[1]; abc = name.startswith("abc/"); small = abc or name.startswith("read/") # python tools/clip.py read/<slug> [picture time]: a passage's film (960x540) and its picture art/read/<slug>.jpg
PIC = float(sys.argv[2]) if small and len(sys.argv) > 2 else 0.0
END = float(sys.argv[3]) if small and len(sys.argv) > 3 else 99.0 # cut the film here
START = float(sys.argv[4]) if small and len(sys.argv) > 4 else 0.0 # and begin here
if small: sys.argv = sys.argv[:2]; os.makedirs("clips/abc" if abc else "clips/read", exist_ok=True); os.makedirs("art/read", exist_ok=True)
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else 99.0
if small: t0, t1 = START, END
scene = name.startswith("td/") # python tools/clip.py td/<scene> [picture time]: a Towers cutscene (1280x720) and its picture art/games/film-<scene>.jpg
if scene: PIC = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; t0, t1 = 0.0, 99.0; os.makedirs("clips/td", exist_ok=True)
src = f"art/inbox/{name}.mp4" if small or scene else f"art/inbox/clip-{name}.mp4"; os.makedirs("clips", exist_ok=True)
with av.open(src) as i: # rows that are black in any picture, at the top and at the bottom
    top, bot = 0, 10 ** 6; cuts = []
    for f in i.decode(video=0):
        if not t0 <= f.time <= t1: continue
        r = np.where(f.to_ndarray(format="gray").max(1) > 24)[0]
        if len(r): top, bot = max(top, int(r[0])), min(bot, int(r[-1])); cuts.append((int(r[0]), int(r[-1])))
        else: cuts.append((0, f.height - 1))
        H, W = f.height, f.width
if scene: # bars only in some shots: each run of pictures with bars is cut by itself
    has = [a > 8 or b < H - 9 for a, b in cuts]; i0 = 0; box = [None] * len(cuts)
    while i0 < len(cuts):
        j = i0
        while j < len(cuts) and has[j] == has[i0]: j += 1
        if has[i0]: a, b = max(c[0] for c in cuts[i0:j]) + 3, min(c[1] for c in cuts[i0:j]) - 3; hh = (b - a) // 2 * 2; ww = hh * W // H // 2 * 2; box[i0:j] = [(a, hh, (W - ww) // 2, ww)] * (j - i0); print(f"bars in pictures {i0} to {j - 1}: keeping {ww}x{hh}")
        i0 = j
    top, bot = 0, H - 1
bars = (top > 8 or bot < H - 9) and bot - top > H * .6
if bars: h = (bot - top - 6) // 2 * 2; w = h * W // H // 2 * 2; y = top + 3; x = (W - w) // 2; print(f"black bars: keeping {w}x{h} at {x},{y}")
with av.open(src) as i, av.open(f"clips/{name}.mp4", "w", options={"movflags": "+faststart"}) as o:
    v = i.streams.video[0]; s = o.add_stream("libx264", rate=v.average_rate); OW, OH = (960, 540) if small else (v.width, v.height); s.width, s.height, s.pix_fmt = OW, OH, "yuv420p"
    s.time_base = s.codec_context.time_base = tb = Fraction(1, 1) / Fraction(v.average_rate); pic = None; s.options = {"crf": "27" if small else "28" if scene else "25", "preset": "slow", "profile": "high", "level": "4.0"}; n = 0
    for f in i.decode(v):
        if not t0 <= f.time <= t1: continue
        if scene and box[n]: y, h, x, w = box[n]
        g = av.VideoFrame.from_ndarray(np.ascontiguousarray(f.to_ndarray(format="rgb24")[y:y + h, x:x + w]), "rgb24").reformat(OW, OH, "yuv420p", interpolation="LANCZOS") if bars or (scene and box[n]) else f.reformat(OW, OH, "yuv420p", interpolation="LANCZOS");
        if (small or scene) and pic is None and f.time >= PIC: pic = g
        g.pts = n; g.time_base = tb; g.pict_type = 0; n += 1; o.mux(s.encode(g))
    o.mux(s.encode())
    want = n / float(v.average_rate)
    print(f"video {v.width}x{v.height}, {n} pictures, {n / float(v.average_rate):.2f} s")
if (small and not abc) or scene:
    with av.open(f"art/games/film-{name[3:]}.jpg" if scene else f"art/{name}.jpg", "w", format="image2") as o:
        s = o.add_stream("mjpeg", rate=1); s.width, s.height, s.pix_fmt = 640, 360, "yuvj420p"; s.options = {"qmin": "4", "qmax": "4"}; q = pic.reformat(640, 360, "yuvj420p", interpolation="LANCZOS"); q.pts = 0; o.mux(s.encode(q)); o.mux(s.encode())
with av.open(f"clips/{name}.mp4") as i: # the length really has to be right: a wrong one ends the film at once
    s = i.streams.video[0]; t = [f.time for f in i.decode(s)]; got = float(s.duration * s.time_base); print(f"check: length {got:.2f} s, last picture at {t[-1]:.2f} s"); assert abs(got - want) < .1 and abs(t[-1] - want) < .1
R = 44100
with av.open(src) as i:
    r = av.AudioResampler("fltp", "stereo", R); a = np.concatenate([x.to_ndarray() for f in i.decode(audio=0) for x in r.resample(f)], 1)
a = a[:, int(t0 * R):int(min(t1 * R, a.shape[1]))]; peak = float(np.abs(a).max()); print(f"sound peak {peak:.2f}, average {np.sqrt((a ** 2).mean()):.3f}")
a = a * min(.7 / max(peak, .01), 3 if small else 99); # a quiet film stays quiet
k = int(.35 * R); a[:, -k:] *= np.linspace(1, 0, k)
with av.open(f"clips/{name}.mp3", "w") as o:
    s = o.add_stream("libmp3lame", rate=R, layout="stereo"); s.bit_rate = 96000
    f = av.AudioFrame.from_ndarray(np.ascontiguousarray(a, np.float32), "fltp", "stereo"); f.sample_rate = R
    for x in av.AudioResampler("s16p", "stereo", R, 1152).resample(f): o.mux(s.encode(x))
    o.mux(s.encode())
