"""Generate the voiceover for each script and word-level timings for captions."""
import sys, os, re, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
from kokoro_onnx import Kokoro

ROOT = "/home/user/twistory-shorts/bramblecott"
VOICE = os.environ.get("VOICE", "af_heart")
SPEED = float(os.environ.get("SPEED", "1.08"))
SR = 24000
k = Kokoro(f"{ROOT}/models/kokoro-v1.0.onnx", f"{ROOT}/models/voices-v1.0.bin")

# spoken respellings (captions keep the real spelling; word count must stay the same)
SAY = {"Bramblecott": "Bramblecot", "Bramblecott's": "Bramblecot's"}
def spoken(sent):
    for a, b in SAY.items(): sent = re.sub(rf"\b{a}\b", b, sent)
    return sent

def sentences(text):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p for p in parts if p]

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
    lead = 0.15
    chunks = [np.zeros(int(lead * SR), np.float32)]
    t = lead; beats = []; words = []
    for bi, beat in enumerate(script["beats"]):
        bstart = t
        for si, sent in enumerate(sentences(beat[0])):
            a, sr = k.create(spoken(sent), voice=VOICE, speed=SPEED, lang="en-us")
            assert sr == SR
            a = trim(a.astype(np.float32))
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
