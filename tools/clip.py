"""Makes a boss entrance ready for the app: python tools/clip.py troll [start] [end]
Black bars (Flow sometimes adds them) are found by themselves and cut off, keeping 16:9.
Reads art/inbox/clip-<name>.mp4 (as downloaded from Flow, not in git) and writes clips/<name>.mp4 (H.264, no sound track,
starts playing at once on iPhone) and clips/<name>.mp3 (the sound on its own, soft, fading out; the app plays it like its other sounds)."""
import sys, os, av, numpy as np
from fractions import Fraction
name = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else 99.0
src = f"art/inbox/clip-{name}.mp4"; os.makedirs("clips", exist_ok=True)
with av.open(src) as i: # rows that are black in any picture, at the top and at the bottom
    top, bot = 0, 10 ** 6
    for f in i.decode(video=0):
        r = np.where(f.to_ndarray(format="gray").max(1) > 24)[0]
        if len(r): top, bot = max(top, int(r[0])), min(bot, int(r[-1]))
        H, W = f.height, f.width
bars = (top > 8 or bot < H - 9) and bot - top > H * .6
if bars: h = (bot - top - 6) // 2 * 2; w = h * W // H // 2 * 2; y = top + 3; x = (W - w) // 2; print(f"black bars: keeping {w}x{h} at {x},{y}")
with av.open(src) as i, av.open(f"clips/{name}.mp4", "w", options={"movflags": "+faststart"}) as o:
    v = i.streams.video[0]; s = o.add_stream("libx264", rate=v.average_rate); s.width, s.height, s.pix_fmt = v.width, v.height, "yuv420p"
    s.time_base = s.codec_context.time_base = tb = Fraction(1, 1) / Fraction(v.average_rate); s.options = {"crf": "25", "preset": "slow", "profile": "high", "level": "4.0"}; n = 0
    for f in i.decode(v):
        if not t0 <= f.time <= t1: continue
        g = av.VideoFrame.from_ndarray(np.ascontiguousarray(f.to_ndarray(format="rgb24")[y:y + h, x:x + w]), "rgb24").reformat(W, H, "yuv420p", interpolation="LANCZOS") if bars else f.reformat(format="yuv420p"); g.pts = n; g.time_base = tb; g.pict_type = 0; n += 1; o.mux(s.encode(g))
    o.mux(s.encode())
    want = n / float(v.average_rate)
    print(f"video {v.width}x{v.height}, {n} pictures, {n / float(v.average_rate):.2f} s")
with av.open(f"clips/{name}.mp4") as i: # the length really has to be right: a wrong one ends the film at once
    s = i.streams.video[0]; t = [f.time for f in i.decode(s)]; got = float(s.duration * s.time_base); print(f"check: length {got:.2f} s, last picture at {t[-1]:.2f} s"); assert abs(got - want) < .1 and abs(t[-1] - want) < .1
R = 44100
with av.open(src) as i:
    r = av.AudioResampler("fltp", "stereo", R); a = np.concatenate([x.to_ndarray() for f in i.decode(audio=0) for x in r.resample(f)], 1)
a = a[:, int(t0 * R):int(min(t1 * R, a.shape[1]))]; peak = float(np.abs(a).max()); print(f"sound peak {peak:.2f}, average {np.sqrt((a ** 2).mean()):.3f}")
a = a * (.7 / max(peak, .01)); k = int(.35 * R); a[:, -k:] *= np.linspace(1, 0, k)
with av.open(f"clips/{name}.mp3", "w") as o:
    s = o.add_stream("libmp3lame", rate=R, layout="stereo"); s.bit_rate = 96000
    f = av.AudioFrame.from_ndarray(np.ascontiguousarray(a, np.float32), "fltp", "stereo"); f.sample_rate = R
    for x in av.AudioResampler("s16p", "stereo", R, 1152).resample(f): o.mux(s.encode(x))
    o.mux(s.encode())
