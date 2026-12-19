"""Video specs live in videos/<slug>.json. Each beat: text (narration), label (None | "TEXT" | ["count", end, suffix, start?]), fx (None|boom|flash|shake)."""
import os, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(path):
    s = json.load(open(path))
    beats = []
    for b in s["beats"]:
        lab = b.get("label")
        if isinstance(lab, list): lab = tuple(lab)
        beats.append((b["text"], None, [], lab, b.get("fx")))
    s = dict(s); s["beats"] = beats
    return s
SCRIPTS = [_load(p) for p in sorted(glob.glob(f"{ROOT}/videos/*.json"))]
def index_of(slug):
    return next(i for i, s in enumerate(SCRIPTS) if s["slug"] == slug)
