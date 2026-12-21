"""Orpheus TTS (Canopy Labs, Apache-2.0) via a local llama-server + SNAC decoder.

Usage: python3 orpheus_synth.py jobs.json      (jobs = [[text, out_wav], ...])
Needs llama-server running Orpheus-3b-FT-Q8_0.gguf on ORPHEUS_URL (default http://127.0.0.1:8088).
"""
import sys, os, json, urllib.request, subprocess, time
from pathlib import Path
import numpy as np, soundfile as sf, torch

URL = os.environ.get("ORPHEUS_URL", "http://127.0.0.1:8088")
VOICE = os.environ.get("ORPHEUS_VOICE", "dan")
TEMP = float(os.environ.get("ORPHEUS_TEMP", "0.6"))
TOP_P = float(os.environ.get("ORPHEUS_TOP_P", "0.9"))
REP = float(os.environ.get("ORPHEUS_REP", "1.1"))
AUDIO0, EOS = 128266, 128258
torch.set_num_threads(int(os.environ.get("SNAC_THREADS", "4")))

_snac = None
def snac():
    global _snac
    if _snac is None:
        if not hasattr(torch.jit, "script"): torch.jit.script = lambda f: f   # removed in newer torch
        from snac import SNAC
        _snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval()
    return _snac

def post(path, body, timeout=1800):
    import time
    for k in range(30):   # survive a llama-server restart
        try:
            req = urllib.request.Request(URL + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=timeout))
        except Exception as e:
            if k == 29: raise
            print("  llama-server not answering, retrying:", e, flush=True); time.sleep(20)

def tokens_for(text, seed):
    ids = [t if isinstance(t, int) else t["id"] for t in post("/tokenize", {"content": f"{VOICE}: {text}"})["tokens"]]
    prompt = [128259, 128000] + ids + [128009, 128260]
    max_tok = int(min(4000, 120 + len(text) * 14))          # ~82 tokens per second of speech
    r = post("/completion", {"prompt": prompt, "n_predict": max_tok, "temperature": TEMP, "top_p": TOP_P,
                             "repeat_penalty": REP, "repeat_last_n": 64, "seed": seed, "return_tokens": True,
                             "stop": [], "cache_prompt": False})
    toks = r.get("tokens") or []
    if EOS in toks: toks = toks[:toks.index(EOS)]
    if 128257 in toks: toks = toks[toks.index(128257) + 1:]   # start-of-audio marker
    return [t for t in toks if t >= AUDIO0]

def decode(toks):
    codes = [t - AUDIO0 - (i % 7) * 4096 for i, t in enumerate(toks)]
    n = len(codes) // 7
    if n < 2: return np.zeros(2400, np.float32)
    c = np.array(codes[:n * 7]).reshape(n, 7)
    if (c < 0).any() or (c > 4095).any():
        c = np.clip(c, 0, 4095)
    l0 = torch.tensor(c[:, 0]).unsqueeze(0)
    l1 = torch.tensor(c[:, [1, 4]].reshape(-1)).unsqueeze(0)
    l2 = torch.tensor(c[:, [2, 3, 5, 6]].reshape(-1)).unsqueeze(0)
    with torch.inference_mode():
        a = snac().decode([l0, l1, l2]).squeeze().numpy().astype(np.float32)
    return a

def synth(text, out, seed=7):
    tj = out + ".tok.json"
    if os.path.exists(tj): toks = json.load(open(tj))
    else:
        toks = tokens_for(text, seed); json.dump(toks, open(tj, "w"))
    a = decode(toks)
    sf.write(out + ".part.wav", a, 24000); os.replace(out + ".part.wav", out)
    return len(toks), len(a) / 24000

LLAMA = os.environ.get("LLAMA_SERVER", "/home/user/ext/llama.cpp/build/bin/llama-server")
GGUF = os.environ.get("ORPHEUS_GGUF", "/home/user/models_orpheus/Orpheus-3b-FT-Q8_0.gguf")
def ensure_server():
    """Start llama-server with Orpheus if nothing answers on ORPHEUS_URL (--cache-ram 0: its prompt cache otherwise grows until
    the model is pushed out of RAM). Never run a 3D render or other heavy job at the same time: it slows Orpheus ~10x."""
    try: urllib.request.urlopen(URL + "/health", timeout=5); return
    except Exception: pass
    port = URL.rsplit(":", 1)[-1]
    subprocess.Popen([LLAMA, "-m", GGUF, "-c", "8192", "-t", "4", "-cram", "0", "--port", port, "--host", "127.0.0.1", "-np", "1"],
                     stdout=open("/tmp/llama_orpheus.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(120):
        time.sleep(2)
        try: urllib.request.urlopen(URL + "/health", timeout=5); return
        except Exception: pass
    raise SystemExit("llama-server with Orpheus did not start; see /tmp/llama_orpheus.log")

_rec = None
def asr_score(a, text):
    """Share of script words the speech recogniser hears (Parakeet), so garbled takes get redone."""
    global _rec
    import re, difflib, sherpa_onnx
    if _rec is None:
        M = os.environ.get("ASR_MODEL") or str(Path(__file__).resolve().parent.parent / "models" / "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
        _rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx",
            joiner=f"{M}/joiner.int8.onnx", tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
    st = _rec.create_stream(); st.accept_waveform(24000, a); _rec.decode_stream(st)
    n = lambda t: [re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'")).strip("'") for w in t.split() if re.sub(r"[^a-z0-9]", "", w.lower())]
    # homophones the recogniser can't tell apart ("Brooke's" sounds like "Brooks", "Wren" like "ren")
    def canon(w):
        w = re.sub(r"'s$|s$", "", w).replace("'", "")
        return {"ren": "wren", "brook": "brooke", "rens": "wren"}.get(w, w)
    ref, hyp = [canon(w) for w in n(text)], [canon(w) for w in n(st.result.text)]
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    m = sum(x.size for x in sm.get_matching_blocks())
    word = m / max(1, len(ref)) - 0.5 * max(0, len(hyp) - len(ref)) / max(1, len(ref))
    # letters only, so "twenty-nine"/"twenty nine" and "bookstore"/"book store" count as the same
    ca, cb = "".join(ref), "".join(hyp)
    char = difflib.SequenceMatcher(a=ca, b=cb, autojunk=False).ratio() if ca else 0
    return max(word, char - 0.02), st.result.text

def good_take(text, out):
    """Up to 4 seeds; keep the first take that is clearly right, else the best one."""
    words = len(text.split()); best = None
    for k, seed in enumerate([7, 21, 42, 99]):
        tj = out + f".s{seed}.tok.json"
        if os.path.exists(tj): toks = json.load(open(tj))
        else: toks = tokens_for(text, seed); json.dump(toks, open(tj, "w"))
        a = decode(toks); dur = len(a) / 24000
        sc, heard = asr_score(a, text)
        wps = words / max(dur, 0.1)
        if not (1.3 <= wps <= 5.6): sc -= 0.3          # runaway or cut-short take
        print(f"  seed {seed}: {dur:.1f}s score {sc:.2f} | {heard[:70]}", flush=True)
        if best is None or sc > best[0]: best = (sc, a)
        if sc >= 0.95: break
    sf.write(out + ".part.wav", best[1], 24000); os.replace(out + ".part.wav", out)
    return best[0], len(best[1]) / 24000

if __name__ == "__main__":
    jobs = json.load(open(sys.argv[1]))
    if any(not os.path.exists(o) for _, o in jobs): ensure_server()
    for j, (text, out) in enumerate(jobs):
        if os.path.exists(out): continue
        sc, d = good_take(text, out)
        print(f"[{j+1}/{len(jobs)}] orpheus {VOICE} {d:.1f}s score {sc:.2f}  {text[:60]}", flush=True)
