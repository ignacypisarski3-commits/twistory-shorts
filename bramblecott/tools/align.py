"""Replace estimated caption word times with speech-recognizer timestamps where words match."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
def align(i):
    s = SCRIPTS[i]; d = f"/home/user/twistory-shorts/bramblecott/build/{s['slug']}"
    tm = json.load(open(f"{d}/timing.json")); asr = json.load(open(f"{d}/asr.json"))
    words, hyp = tm["words"], asr["hyp"]
    est = [w["s"] for w in words]
    new = [None] * len(words)
    for op, i1, i2, j1, j2 in asr["opcodes"]:
        if op == "equal":
            for k in range(i2 - i1): new[i1 + k] = hyp[j1 + k][1]
        elif op == "replace" and i2 - i1 == 1 and j2 > j1:
            new[i1] = hyp[j1][1]
    # sanity: must be monotonic and close to the estimate (same beat); else drop
    for k, t in enumerate(new):
        if t is not None and abs(t - est[k]) > 2.5: new[k] = None
    # fill gaps by shifting the estimate with neighbouring offsets
    n_fixed = sum(t is not None for t in new)
    for k in range(len(new)):
        if new[k] is None:
            prev = next((j for j in range(k - 1, -1, -1) if new[j] is not None), None)
            off = (new[prev] - est[prev]) if prev is not None else 0.0
            new[k] = est[k] + off
    for k in range(1, len(new)):
        if new[k] <= new[k - 1]: new[k] = new[k - 1] + 0.05
    for k, w in enumerate(words):
        w["s"] = round(new[k], 3)
        nxt = new[k + 1] if k + 1 < len(words) and words[k + 1]["beat"] == w["beat"] else None
        w["e"] = round(min(nxt, w["s"] + 0.9) if nxt else max(w["e"], w["s"] + 0.25), 3)
    tm["words"] = words; json.dump(tm, open(f"{d}/timing.json", "w"), indent=1)
    print(f"{s['slug']}: {n_fixed}/{len(words)} word times taken from speech recognition")
if __name__ == "__main__":
    for x in (sys.argv[1:] or range(len(SCRIPTS))): align(int(x))
