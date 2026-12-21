"""Generate the voiceover for each script and word-level timings for captions."""
import sys, os, re, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
import hashlib, subprocess

ROOT = "/home/user/shorts"
SR = 24000
# Voice engine. "orpheus" (default since 2026-12-21, the owner's pick): Orpheus TTS voice "leo", run locally through
# llama-server (see CLAUDE.md "Voice"); sped up by ORPHEUS_TEMPO to keep Twistory's brisk pace. "kokoro": the original voice.
ENGINE = os.environ.get("TTS_ENGINE", "orpheus")
VOICE = os.environ.get("VOICE", "am_michael")          # Kokoro voice
SPEED = float(os.environ.get("SPEED", "1.1"))          # Kokoro speed
OR_VOICE = os.environ.get("ORPHEUS_VOICE", "leo")
OR_TEMPO = float(os.environ.get("ORPHEUS_TEMPO", "1.1"))
CACHE = f"{ROOT}/build/tts_cache"; os.makedirs(CACHE, exist_ok=True)
if ENGINE == "kokoro":
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{ROOT}/models/kokoro-v1.0.onnx", f"{ROOT}/models/voices-v1.0.bin")

def or_path(text):
    return f"{CACHE}/or_{OR_VOICE}_{hashlib.sha1(text.encode()).hexdigest()[:16]}.wav"

def or_prepare(script):
    """Voice every missing sentence with Orpheus in one run (retakes a sentence when the speech recogniser hears it wrong)."""
    jobs = [[spoken(x), or_path(spoken(x))] for b in script["beats"] for x in sentences(b[0])]
    jobs = [j for j in jobs if not os.path.exists(j[1])]
    if not jobs: return
    jf = f"{CACHE}/or_jobs_{script['slug']}.json"; json.dump(jobs, open(jf, "w"))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "orpheus_synth.py"), jf],
                   check=True, env={**os.environ, "ORPHEUS_VOICE": OR_VOICE})

def synth(text):
    if ENGINE == "kokoro":
        a, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us"); assert sr == SR
        return a.astype(np.float32)
    src = or_path(text)
    if OR_TEMPO != 1.0:
        fast = src.replace(".wav", f"_t{OR_TEMPO}.wav")
        if not os.path.exists(fast):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f"atempo={OR_TEMPO}", "-ar", str(SR), fast], check=True)
        src = fast
    a, sr = sf.read(src, dtype="float32"); assert sr == SR
    v = a[np.abs(a) > 0.02]      # even out loudness between separately generated sentences
    if len(v): a = (a * min(4.0, 0.12 / (np.sqrt(np.mean(v ** 2)) + 1e-9))).clip(-0.99, 0.99).astype(np.float32)
    return a

# spoken respellings (captions keep the real spelling; word count must stay the same)
SAY = {"Poisson": "Pwasson", "Onoda": "Ohnoda", "Hiroo": "Heeroh"} if ENGINE == "kokoro" else {"Poisson": "Pwasson"}  # Orpheus says the Japanese names right
def spoken(sent):
    for a, b in SAY.items(): sent = re.sub(rf"\b{a}\b", b, sent)
    return sent

def sentences(text):
    parts = [p for p in re.split(r'(?<=[.!?])\s+', text.strip()) if p]
    if ENGINE != "orpheus": return parts
    out, buf = [], ""          # Orpheus garbles 1-2 word inputs: join them onto the next sentence
    for p in parts:
        buf = (buf + " " + p).strip()
        if len(buf.split()) >= 3: out.append(buf); buf = ""
    if buf:
        if out: out[-1] = out[-1] + " " + buf
        else: out.append(buf)
    return out

def trim(a, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0: return a
    s = max(0, idx[0] - int(0.02 * SR)); e = min(len(a), idx[-1] + int(0.05 * SR))
    return a[s:e]

def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w: return 1.5  # numbers / symbols
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith("le"): n -= 1
    return max(1, n)

def pauses(a, min_len=0.09, thr=0.015):
    """Return list of (start, end) seconds of internal silences."""
    hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    quiet = env < thr
    out = []; i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * 0.01 >= min_len and i > 5 and j < len(quiet) - 5:
                out.append((i * 0.01, j * 0.01))
            i = j
        else: i += 1
    return out

def word_times(sent, a, t0):
    words = sent.split()
    dur = len(a) / SR
    # clause breaks after words ending with , : ; — or ...
    brk = [i for i, w in enumerate(words[:-1]) if re.search(r"[,;:\u2014]$|\.\.\.$", w)]
    ps = pauses(a)
    # choose the longest pauses, one per clause break, in order
    segs = None
    if brk and len(ps) >= len(brk):
        chosen = sorted(sorted(ps, key=lambda p: p[1] - p[0], reverse=True)[:len(brk)])
        bounds = [0.0]
        for p in chosen: bounds += [p[0], p[1]]
        bounds.append(dur)
        groups = []; start = 0
        for b in brk + [len(words) - 1]:
            groups.append(list(range(start, b + 1))); start = b + 1
        segs = [(groups[g], bounds[2 * g], bounds[2 * g + 1]) for g in range(len(groups))]
    if segs is None:
        segs = [(list(range(len(words))), 0.0, dur)]
    out = []
    for idx, s, e in segs:
        wts = [syl(words[i]) + 0.35 for i in idx]
        tot = sum(wts); t = s
        for i, wt in zip(idx, wts):
            d = (e - s) * wt / tot
            out.append({"w": words[i], "s": round(t0 + t, 3), "e": round(t0 + t + d, 3)})
            t += d
    return out

def build(script):
    if ENGINE == "orpheus": or_prepare(script)
    lead = 0.15
    chunks = [np.zeros(int(lead * SR), np.float32)]
    t = lead; beats = []; words = []
    for bi, beat in enumerate(script["beats"]):
        bstart = t
        for si, sent in enumerate(sentences(beat[0])):
            a = trim(synth(spoken(sent)))
            words += [dict(x, beat=bi) for x in word_times(sent, a, t)]
            chunks.append(a); t += len(a) / SR
            gap = 0.12
            chunks.append(np.zeros(int(gap * SR), np.float32)); t += gap
        beats.append({"s": round(bstart, 3), "e": round(t, 3)})
    tail = 0.35
    chunks.append(np.zeros(int(tail * SR), np.float32)); t += tail
    beats[-1]["e"] = round(t, 3)
    audio = np.concatenate(chunks)
    d = f"{ROOT}/build/{script['slug']}"; os.makedirs(d, exist_ok=True)
    sf.write(f"{d}/voice.wav", audio, SR)
    json.dump({"duration": round(t, 3), "beats": beats, "words": words}, open(f"{d}/timing.json", "w"), indent=1)
    return t

if __name__ == "__main__":
    only = sys.argv[1:]
    for s in SCRIPTS:
        if only and s["slug"] not in only: continue
        print(s["slug"], round(build(s), 1), "s", flush=True)
