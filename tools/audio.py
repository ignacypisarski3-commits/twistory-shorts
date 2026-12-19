"""Mix voice + generated music bed + sound effects, then loudness-normalise."""
import sys, os, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
ROOT = "/home/user/shorts"; SR = 48000

def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR); y = np.zeros_like(x); z = 0.0
    # vectorised one-pole via lfilter-like recursion in chunks
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)

def note(f, dur, kind="pad"):
    t = np.arange(int(dur * SR)) / SR
    if kind == "pad":
        w = sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.3 for h in range(1, 6))
        w += 0.5 * np.sin(2 * np.pi * f * 1.003 * t)
        env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    elif kind == "pluck":
        w = sum(np.sin(2 * np.pi * f * h * t) / h ** 2 for h in range(1, 5))
        env = np.exp(-t * 6)
    elif kind == "bass":
        w = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
        env = np.minimum(1, t / 0.02) * np.exp(-t * 2.5)
    return w * env

def music(dur, idx):
    rs = np.random.RandomState(idx)
    bpm = [96, 100, 92, 104, 98, 90, 94, 88, 102, 106][idx % 10]
    beat = 60 / bpm; bar = 4 * beat
    root = [57, 55, 52, 53, 50, 57, 52, 55, 53, 50][idx % 10]   # midi
    prog = [[0, 3, 7], [-4, 0, 3], [-9, -5, -2], [-2, 2, 5]]    # i, VI, IV(ish), VII  (minor feel)
    m = lambda n: 440 * 2 ** ((n - 69) / 12)
    n = int((dur + 2) * SR); out = np.zeros(n)
    t = 0.0; ci = 0
    while t < dur + 1:
        ch = prog[ci % 4]; s = int(t * SR)
        for iv in ch:
            seg = note(m(root + iv), bar * 1.05, "pad") * 0.10
            e = min(n, s + len(seg)); out[s:e] += seg[:e - s]
        # bass on beats 1 and 3
        for b in (0, 2):
            seg = note(m(root + ch[0] - 24), beat * 1.8, "bass") * 0.35
            ss = s + int(b * beat * SR); e = min(n, ss + len(seg))
            if ss < n: out[ss:e] += seg[:e - ss]
        # arpeggio plucks on 8ths
        for k in range(8):
            iv = ch[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 12
            seg = note(m(root + iv), beat * 0.6, "pluck") * 0.09
            ss = s + int(k * beat / 2 * SR); e = min(n, ss + len(seg))
            if ss < n: out[ss:e] += seg[:e - ss]
        # soft tick hats
        for k in range(8):
            ss = s + int((k + 0.5) * beat / 2 * SR) if False else s + int(k * beat / 2 * SR)
            L = int(0.03 * SR); hh = rs.normal(0, 1, L) * np.exp(-np.arange(L) / (0.006 * SR)) * 0.05
            hh = hh - lowpass(hh, 6000)
            e = min(n, ss + L)
            if ss < n: out[ss:e] += hh[:e - ss]
        t += bar; ci += 1
    out = lowpass(out, 3500)
    fade = np.minimum(1, np.arange(n) / (1.0 * SR))
    end = int(dur * SR); tail = np.ones(n); tail[max(0, end - int(0.6 * SR)):] = np.linspace(1, 0, n - max(0, end - int(0.6 * SR)))
    return (out * fade * tail)[:int(dur * SR)]

def whoosh():
    L = int(0.35 * SR); rs = np.random.RandomState(7)
    x = rs.normal(0, 1, L); t = np.arange(L) / L
    y = lowpass(x, 2500) - lowpass(x, 250)
    env = np.sin(np.pi * t ** 0.7) ** 2
    return y * env * 0.6

def boom():
    L = int(1.0 * SR); t = np.arange(L) / SR
    f = 60 * np.exp(-t * 1.5) + 30
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 3.5)
    rs = np.random.RandomState(3); x[:int(0.05 * SR)] += rs.normal(0, 0.6, int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / (0.01 * SR))
    return x * 0.9

def pop():
    L = int(0.08 * SR); t = np.arange(L) / SR
    f = 500 + 900 * t / 0.08
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45) * 0.25

def add(buf, x, t, gain=1.0):
    s = int(t * SR)
    if s < 0: x = x[-s:]; s = 0
    e = min(len(buf), s + len(x))
    if e > s: buf[s:e] += x[:e - s] * gain

def mix(script, idx):
    d = f"{ROOT}/build/{script['slug']}"
    tm = json.load(open(f"{d}/timing.json"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/voice.wav", "-ar", str(SR), "-ac", "1", f"{d}/voice48.wav"], check=True)
    v, sr = sf.read(f"{d}/voice48.wav"); assert sr == SR
    dur = tm["duration"]; n = int(np.ceil(dur * SR))
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
    mus = music(dur, idx); mus = np.pad(mus, (0, n - len(mus)))[:n]
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    vdb = db(v[np.abs(v) > 0.01])
    mus = mus * 10 ** ((vdb - 17 - db(mus)) / 20)
    # duck music under speech
    hop = int(0.05 * SR)
    env = np.repeat([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, n, hop)], hop)[:n]
    env = lowpass(env, 3)
    duck = 1 - 0.45 * np.clip(env / 0.08, 0, 1)
    fx = np.zeros(n)
    wh, bm, pp = whoosh(), boom(), pop()
    import render
    for sg in render.segments(script, tm["beats"])[1:]:
        add(fx, wh, sg["s"] - 0.12, 0.17)
    for bi, (b, bt) in enumerate(zip(script["beats"], tm["beats"])):
        s = 0.0 if bi == 0 else bt["s"]
        if b[4] == "boom": add(fx, bm, s, 0.55)
        if b[3]: add(fx, pp, s + 0.05, 0.45)
    out = v + mus * duck + fx
    out = out / (np.max(np.abs(out)) + 1e-9) * 0.95
    sf.write(f"{d}/mix_raw.wav", out.astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/mix_raw.wav", "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled", "-ar", str(SR), f"{d}/mix.wav"], check=True)

if __name__ == "__main__":
    only = sys.argv[1:]
    for i, s in enumerate(SCRIPTS):
        if only and s["slug"] not in only: continue
        mix(s, i); print("mixed", s["slug"], flush=True)
