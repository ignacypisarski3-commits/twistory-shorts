"""Transcribe each voiceover; report word differences vs the script and save word timestamps."""
import sys, os, re, json, difflib
import numpy as np, soundfile as sf, sherpa_onnx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
M = "/home/user/twistory-shorts/bramblecott/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx",
        joiner=f"{M}/joiner.int8.onnx", tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
NUM = {"thirty-five": "35", "twenty-five": "25", "twenty-one": "21", "twenty-nine": "29"}
def norm(w):
    w = w.lower().replace("\u2019", "'")
    return re.sub(r"[^a-z0-9']", "", w)
def transcribe(path, t0=0.0):
    a, sr = sf.read(path, dtype="float32")
    st = rec.create_stream(); st.accept_waveform(sr, a); rec.decode_stream(st)
    r = st.result
    return r.text, list(r.tokens), [t0 + x for x in r.timestamps]
def words_from_tokens(toks, ts):
    out = []
    for tk, t in zip(toks, ts):
        if tk.startswith(" ") or tk.startswith("\u2581") or not out:
            out.append([tk.strip().lstrip("\u2581"), t])
        else: out[-1][0] += tk
    return out
def check(i):
    s = SCRIPTS[i]; d = f"/home/user/twistory-shorts/bramblecott/build/{s['slug']}"
    tm = json.load(open(f"{d}/timing.json"))
    a, sr = sf.read(f"{d}/voice.wav", dtype="float32")
    hyp = []
    # decode per beat so long audio stays accurate
    for b in tm["beats"]:
        seg = a[int(b["s"] * sr): int(b["e"] * sr)]
        stt = rec.create_stream(); stt.accept_waveform(sr, seg); rec.decode_stream(stt)
        hyp += [[w, t + b["s"]] for w, t in words_from_tokens(list(stt.result.tokens), list(stt.result.timestamps))]
    ref = [norm(w["w"]) for w in tm["words"]]
    hw = [norm(w) for w, _ in hyp]
    sm = difflib.SequenceMatcher(a=ref, b=hw, autojunk=False)
    diffs = [(op, " ".join(ref[i1:i2]), " ".join(hw[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    acc = sum(x.size for x in sm.get_matching_blocks()) / len(ref)
    json.dump({"hyp": hyp, "opcodes": sm.get_opcodes()}, open(f"{d}/asr.json", "w"))
    print(f"{s['slug']}: {acc*100:.1f}% of script words recognised; differences: {diffs}")
if __name__ == "__main__":
    for x in (sys.argv[1:] or range(len(SCRIPTS))): check(int(x))
