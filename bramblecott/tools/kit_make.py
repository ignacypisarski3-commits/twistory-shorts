"""Make one Bramblecott Short with the /roblox kit (claude-animation-skills, MIT):
Chatterbox voice -> speech check -> word timings -> 3D story render -> music + sound effects -> mux -> quality checks.
Usage: python3 tools/kit_make.py <slug>        (spec: videos/<slug>.json with "engine": "kit")
Needs: /home/user/ext/claude-animation-skills with kit/node_modules (three) + kit/vendor/gsap.min.js, HyperFrames via npx,
       /home/user/cbenv (Chatterbox). See README.md."""
import sys, os, json, subprocess, time, math
from pathlib import Path
T = Path(__file__).resolve().parent; ROOT = T.parent
sys.path.insert(0, str(T)); sys.path.insert(0, os.environ.get("ANIM_KIT", "/home/user/ext/claude-animation-skills/kit"))
import numpy as np, soundfile as sf
import anim, kit_template, audio
from scripts import index_of

WREN = {"skin": "#f5c79f", "shirt": "#f2b316", "hoodie": True, "string": "#ffffff", "pants": "#2f3a55", "hair": ["long", "#5a3520"],
        "shoes": "#7a4a2e", "sole": "#ffffff", "face": {"freckles": True, "brow": "#3a2015"}}
BROOKE = {"skin": "#f5d2b5", "shirt": "#ff4f9a", "collar": "#ffffff", "pants": "#3b3f5c", "hair": ["pony", "#f3d36b"],
          "shoes": "#ffffff", "sole": "#ff8fb0", "face": {"blush": True, "brow": "#c99a3a"}}
CHARS = {"wren": WREN, "brooke": BROOKE}

def step(name, args):
    print(f"== {name}", flush=True)
    r = subprocess.run([sys.executable, str(T / args[0])] + [str(a) for a in args[1:]])
    if r.returncode: sys.exit(f"FAILED at step: {name}")

def mix(slug, idx, dur, cuts, booms, label_t):
    d = ROOT / "build" / slug; SR = audio.SR
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", d / "voice.wav", "-ar", str(SR), "-ac", "1", d / "voice48.wav"], check=True)
    v, sr = sf.read(d / "voice48.wav"); n = int(math.ceil(dur * SR)); v = np.pad(v, (0, max(0, n - len(v))))[:n]
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
    mus = audio.music(dur, idx); mus = np.pad(mus, (0, n - len(mus)))[:n]
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    mus = mus * 10 ** ((db(v[np.abs(v) > 0.01]) - 17 - db(mus)) / 20)
    hop = int(0.05 * SR); env = np.repeat([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, n, hop)], hop)[:n]
    duck = 1 - 0.45 * np.clip(audio.lowpass(env, 3) / 0.08, 0, 1)
    fx = np.zeros(n)
    for c in cuts: audio.add(fx, audio.whoosh(), c - 0.12, 0.17)
    for b in booms: audio.add(fx, audio.boom(), b, 0.55)
    if label_t is not None: audio.add(fx, audio.pop(), label_t + 0.05, 0.45)
    out = v + mus * duck + fx; out = out / (np.max(np.abs(out)) + 1e-9) * 0.95
    sf.write(d / "mix_raw.wav", out.astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", d / "mix_raw.wav", "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:level=disabled", "-ar", str(SR), d / "mix.wav"], check=True)

def main(slug):
    t_start = time.time(); i = index_of(slug); d = ROOT / "build" / slug
    if os.environ.get("SKIP_VOICE") != "1":
        step("voiceover (Chatterbox)", ["tts.py", slug]); step("speech check", ["asr.py", i]); step("caption sync", ["align.py", i])
    spec = json.load(open(ROOT / "videos" / f"{slug}.json")); tm = json.load(open(d / "timing.json")); dur = tm["duration"]
    shots, cuts, booms = [], [], []
    for bi, (b, bt) in enumerate(zip(spec["beats"], tm["beats"])):
        s0, s1 = (0.0 if bi == 0 else bt["s"]), bt["e"]; sl = b["shots"]
        for k, sh in enumerate(sl):
            x = dict(sh); x["t0"] = round(s0 + (s1 - s0) * k / len(sl), 3); x["t1"] = round(s0 + (s1 - s0) * (k + 1) / len(sl), 3)
            if k == 0 and b.get("fx") and "fx" not in x: x["fx"] = b["fx"]
            if shots: cuts.append(x["t0"])
            if x.get("fx") == "boom": booms.append(x["t0"])
            shots.append(x)
    label = spec["beats"][0].get("label")
    kspec = {"pr": float(os.environ.get("KIT_PR", "0.5")), "chars": {**CHARS, **spec.get("chars", {})}, "shots": shots,
             "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in tm["words"]],
             "label": {"text": label, "t0": 0.1, "t1": tm["beats"][0]["e"]} if label else None}
    print("== 3D render (kit)", flush=True)
    work = d / "kitwork"; anim.prepare(kit_template.build_template(d / "story.html"), kspec, dur, work, three=True)
    anim.render(work, d / "video_noaudio.mp4")
    print("== mix", flush=True); mix(slug, i, dur, cuts, booms, 0.1 if label else None)
    (ROOT / "output").mkdir(exist_ok=True); out = ROOT / "output" / f"{slug}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", d / "video_noaudio.mp4", "-i", d / "mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    step("quality checks", ["qa.py", i])
    print(f"OK: {out} in {round((time.time() - t_start) / 60, 1)} min", flush=True)

if __name__ == "__main__":
    main(sys.argv[1])
