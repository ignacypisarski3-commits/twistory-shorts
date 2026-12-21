"""Generate the voiceover for each script and word-level timings for captions."""
import sys, os, re, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
import hashlib, json as _json, subprocess, urllib.request

ROOT = "/home/user/twistory-shorts/bramblecott"
VOICE = os.environ.get("VOICE", "Bill")            # ElevenLabs voice on fal.ai (male storyteller)
SPEED = float(os.environ.get("SPEED", "1.0"))
MODEL = "fal-ai/elevenlabs/tts/multilingual-v2"
PRICE_PER_1K_CHARS = 0.10                           # estimate for spend.json
SR = 24000
CACHE = f"{ROOT}/build/tts_cache"; os.makedirs(CACHE, exist_ok=True)

ENGINE = os.environ.get("TTS_ENGINE", "orpheus")   # 2026-12-20: owner asked for Orpheus on all Bramblecott Shorts (voice "leo")
CB_PY = "/home/user/cbenv/bin/python"
OR_VOICE = os.environ.get("ORPHEUS_VOICE", "leo")

def or_path(text):
    return f"{CACHE}/or_{OR_VOICE}_{hashlib.sha1(text.encode()).hexdigest()[:16]}.wav"

def or_prepare(script):
    """Voice every missing sentence with Orpheus (needs llama-server with the Orpheus GGUF, see README)."""
    jobs = [[spoken(x), or_path(spoken(x))] for b in script["beats"] for x in sentences(b[0])]
    jobs = [j for j in jobs if not os.path.exists(j[1])]
    if not jobs: return
    jf = f"{CACHE}/or_jobs_{script['slug']}.json"; _json.dump(jobs, open(jf, "w"))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "orpheus_synth.py"), jf],
                   check=True, env={**os.environ, "ORPHEUS_VOICE": OR_VOICE})

def cb_path(text):
    return f"{CACHE}/cb_{hashlib.sha1(('cb-default|' + text).encode()).hexdigest()[:16]}.wav"

def cb_prepare(script):
    """Voice every missing sentence of a script in one Chatterbox run (loads the model once)."""
    jobs = [[spoken(x), cb_path(spoken(x))] for b in script["beats"] for x in sentences(b[0])]
    jobs = [j for j in jobs if not os.path.exists(j[1])]
    if not jobs: return
    jf = f"{CACHE}/cb_jobs_{script['slug']}.json"; _json.dump(jobs, open(jf, "w"))
    subprocess.run([CB_PY, os.path.join(os.path.dirname(os.path.abspath(__file__)), "cb_synth.py"), jf], check=True)
if ENGINE == "kokoro":
    from kokoro_onnx import Kokoro
    _k = Kokoro(f"{ROOT}/models/kokoro-v1.0.onnx", f"{ROOT}/models/voices-v1.0.bin")
    KVOICE = os.environ.get("KVOICE", "bm_george"); KSPEED = float(os.environ.get("KSPEED", "1.0"))

def synth(text):
    if ENGINE == "orpheus":
        a, sr = sf.read(or_path(text), dtype="float32"); assert sr == SR, sr
        return a
    if ENGINE == "chatterbox":
        a, sr = sf.read(cb_path(text), dtype="float32"); assert sr == SR, sr
        return a
    if ENGINE == "kokoro":
        a, sr = _k.create(text, voice=KVOICE, speed=KSPEED, lang="en-gb" if KVOICE.startswith("b") else "en-us"); assert sr == SR
        return a.astype("float32")
    """One sentence -> mono float32 at SR. Cached by text+voice+speed so re-runs cost nothing."""
    key = hashlib.sha1(f"{MODEL}|{VOICE}|{SPEED}|{text}".encode()).hexdigest()[:16]
    mp3, wav = f"{CACHE}/{key}.mp3", f"{CACHE}/{key}.wav"
    if not os.path.exists(mp3):
        body = _json.dumps({"text": text, "voice": VOICE, "speed": SPEED, "stability": 0.5, "similarity_boost": 0.75}).encode()
        r = _json.load(urllib.request.urlopen(urllib.request.Request(f"https://fal.run/{MODEL}", data=body, headers={"Content-Type": "application/json"}), timeout=180))
        urllib.request.urlretrieve(r["audio"]["url"], mp3 + ".part"); os.replace(mp3 + ".part", mp3)
        log = f"{ROOT}/spend.json"; sp = _json.load(open(log))
        sp["tts_chars"] = sp.get("tts_chars", 0) + len(text); sp["est_usd"] = round(sp["est_usd"] + len(text) / 1000 * PRICE_PER_1K_CHARS, 3)
        _json.dump(sp, open(log, "w"))
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True)
    a, sr = sf.read(wav, dtype="float32"); assert sr == SR
    return a

# spoken respellings (captions keep the real spelling; word count must stay the same)
SAY = {"Wren: one centimeter": "Wren, one centimeter", "Brooke: two": "Brooke, two"}   # Orpheus drops words after "Name:"
def spoken(sent):
    for a, b in SAY.items(): sent = re.sub(rf"\b{a}\b", b, sent)
    return sent

def sentences(text):
    parts = [p for p in re.split(r'(?<=[.!?])\s+', text.strip()) if p]
    if ENGINE in ("chatterbox", "orpheus"):
        # Chatterbox (and Orpheus) garble 1-2 word inputs ("Brooke." -> "idiot"): join them onto the next sentence
        out, buf = [], ""
        for p in parts:
            buf = (buf + " " + p).strip()
            if len(buf.split()) >= 3: out.append(buf); buf = ""
        if buf:
            if out: out[-1] = out[-1] + " " + buf
            else: out.append(buf)
        return out
    return parts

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
    if ENGINE == "chatterbox": cb_prepare(script)
    if ENGINE == "orpheus": or_prepare(script)
    lead = 0.15
    chunks = [np.zeros(int(lead * SR), np.float32)]
    t = lead; beats = []; words = []
    for bi, beat in enumerate(script["beats"]):
        bstart = t
        for si, sent in enumerate(sentences(beat[0])):
            a = trim(synth(spoken(sent)))
            if ENGINE == "orpheus":   # even out loudness between separately generated sentences
                v = a[np.abs(a) > 0.02]
                if len(v): a = (a * min(4.0, 0.12 / (np.sqrt(np.mean(v ** 2)) + 1e-9))).clip(-0.99, 0.99).astype(np.float32)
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
